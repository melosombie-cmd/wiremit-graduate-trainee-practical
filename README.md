# Wiremit transfers service
Python, Flask and SQLite.

## Start
With Docker (Docker Desktop running):

    docker compose up --build

Without Docker (Python 3.10+):

    python -m pip install -r requirements-dev.txt
    python init_db.py --if-missing
    python -m flask --app app.main run --port 8000

Check: http://localhost:8000/health

Reset to fresh sample data: `docker compose down -v` (without Docker, delete `database/wiremit.db`).

## Test

    python -m pytest -v

## Demo (PowerShell)

    $url = "http://localhost:8000"
    # create
    $t = Invoke-RestMethod "$url/transfers" -Method Post -ContentType "application/json" -Body '{"customerId":1,"recipientId":1,"amount":100}'
    $t
    # invalid (shows a 400 error)
    Invoke-RestMethod "$url/transfers" -Method Post -ContentType "application/json" -Body '{"customerId":1,"recipientId":1,"amount":5}'
    # cancel (a second try gives 409)
    Invoke-RestMethod "$url/transfers/$($t.id)/cancel" -Method Patch
    # list
    Invoke-RestMethod "$url/customers/1/transfers?status=CANCELLED"
    # three queries
    docker compose exec api python show_queries.py

Without Docker, the last command is `python show_queries.py`.

## Endpoints
- `GET /health` (503 if the database is unreachable)
- `POST /transfers`
- `GET /transfers/{id}`
- `PATCH /transfers/{id}/cancel`
- `GET /customers/{id}/transfers?status=`

## Assumptions
- SQLite is a file, not a server. The Compose `db` service initialises it in a shared volume.
- Money is stored as integer cents and returned as strings such as "103.00".
- `amount` must be a JSON number with at most 2 decimal places.
- Unknown customer: 400 when creating, 404 when listing.
- Query B counts all statuses; "this month" is the UTC month.

## Focus
Backend: a small, validated API with tests, chosen to be easy to read and troubleshoot.

## What I would do next
- Move to PostgreSQL for concurrent writes.
- Add authentication, so customers only see their own transfers.
- Add idempotency keys, so a retried request cannot send money twice.
- Add pagination and a simple web page.
