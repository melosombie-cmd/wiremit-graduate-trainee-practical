"""Wiremit transfers API. Money is Decimal in Python, integer cents in SQLite."""
import json
import sqlite3
from contextlib import closing
from decimal import Decimal

from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException

from app.db import connect
from app.fee_calculator import calculate_fee

app = Flask(__name__)
app.json.sort_keys = False

MIN_AMOUNT, MAX_AMOUNT = Decimal("10"), Decimal("1000")
STATUSES = ("PENDING", "PAID", "FAILED", "CANCELLED")
MAX_ID = 2**63 - 1  # largest integer SQLite can hold


def error(message, code):
    """Every error has the same shape: {"error": "..."}."""
    return jsonify(error=message), code


def money(cents):
    """10300 -> "103.00". A string, so clients never get float rounding."""
    return f"{Decimal(cents) / 100:.2f}"


def to_json(row):
    """Turn a database row into the API response."""
    return {
        "id": row["id"],
        "customerId": row["customer_id"],
        "recipientId": row["recipient_id"],
        "amount": money(row["amount"]),
        "fee": money(row["fee"]),
        "total": money(row["total"]),
        "status": row["status"],
        "createdAt": row["created_at"],
    }


def find_transfer(db, transfer_id):
    return db.execute("SELECT * FROM transfers WHERE id = ?", (transfer_id,)).fetchone()


def exists(db, sql, *values):
    return db.execute(sql, values).fetchone() is not None


@app.get("/health")
def health():
    try:
        with closing(connect()) as db:
            db.execute("SELECT 1 FROM transfers LIMIT 1")  # proves tables exist
    except sqlite3.Error:
        return jsonify(status="error", error="database unreachable"), 503
    return jsonify(status="ok")


@app.post("/transfers")
def create_transfer():
    # 1. Read JSON. parse_float=Decimal means money is never a float.
    try:
        body = json.loads(request.get_data(), parse_float=Decimal)
    except (ValueError, RecursionError):
        return error("body must be valid JSON", 400)
    if not isinstance(body, dict):
        return error("body must be a JSON object", 400)

    # 2. Check the fields. type() is used because True counts as an int.
    for name in ("customerId", "recipientId"):
        value = body.get(name)
        if type(value) is not int or not 0 < value <= MAX_ID:
            return error(f"{name} is required and must be a positive whole number", 400)
    amount = body.get("amount")
    if type(amount) not in (int, Decimal):
        return error("amount is required and must be a number", 400)
    amount = Decimal(amount)
    if not MIN_AMOUNT <= amount <= MAX_AMOUNT:
        return error("amount must be between 10 and 1000", 400)
    if amount != round(amount, 2):
        return error("amount cannot have more than 2 decimal places", 400)

    customer_id, recipient_id = body["customerId"], body["recipientId"]
    fee = calculate_fee(amount)  # Task 2 function

    # "with db" commits on success and rolls back on error.
    with closing(connect()) as db, db:
        # 3. Check the customer, then that the recipient is theirs.
        if not exists(db, "SELECT 1 FROM customers WHERE id = ?", customer_id):
            return error("customer does not exist", 400)
        if not exists(db, "SELECT 1 FROM recipients WHERE id = ? AND customer_id = ?",
                      recipient_id, customer_id):
            return error("recipient does not belong to this customer", 400)

        # 4. Save in cents. The schema sets created_at.
        cursor = db.execute(
            "INSERT INTO transfers (customer_id, recipient_id, amount, fee, total, status)"
            " VALUES (?, ?, ?, ?, ?, 'PENDING')",
            (customer_id, recipient_id, int(amount * 100), int(fee * 100),
             int((amount + fee) * 100)),
        )
        row = find_transfer(db, cursor.lastrowid)
    return jsonify(to_json(row)), 201


@app.get("/transfers/<int:transfer_id>")
def get_transfer(transfer_id):
    with closing(connect()) as db:
        row = find_transfer(db, transfer_id)
    return jsonify(to_json(row)) if row else error("transfer not found", 404)


@app.patch("/transfers/<int:transfer_id>/cancel")
def cancel_transfer(transfer_id):
    with closing(connect()) as db, db:
        # One UPDATE checks and changes the status, so two requests cannot both win.
        changed = db.execute(
            "UPDATE transfers SET status = 'CANCELLED' WHERE id = ? AND status = 'PENDING'",
            (transfer_id,),
        ).rowcount
        row = find_transfer(db, transfer_id)
    if row is None:
        return error("transfer not found", 404)
    if not changed:
        return error(f"cannot cancel a {row['status']} transfer", 409)
    return jsonify(to_json(row))


@app.get("/customers/<int:customer_id>/transfers")
def list_transfers(customer_id):
    status = request.args.get("status")  # optional filter
    if status is not None and status not in STATUSES:
        return error(f"status must be one of {', '.join(STATUSES)}", 400)

    sql, values = "SELECT * FROM transfers WHERE customer_id = ?", [customer_id]
    if status:
        sql += " AND status = ?"
        values.append(status)
    sql += " ORDER BY created_at DESC, id DESC"  # newest first

    with closing(connect()) as db:
        if not exists(db, "SELECT 1 FROM customers WHERE id = ?", customer_id):
            return error("customer not found", 404)
        rows = db.execute(sql, values).fetchall()
    return jsonify([to_json(row) for row in rows])


@app.errorhandler(HTTPException)
def http_error(exc):
    return error(exc.description, exc.code)  # JSON instead of HTML pages


@app.errorhandler(OverflowError)
def huge_id(exc):
    return error("not found", 404)  # URL id too big for SQLite


@app.errorhandler(sqlite3.Error)
def database_error(exc):
    app.logger.exception("database error")  # details go to the log only
    return error("database error", 503)
