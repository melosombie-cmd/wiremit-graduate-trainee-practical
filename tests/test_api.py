"""API tests. Each test gets its own fresh database."""
import subprocess
import sys
from pathlib import Path

import pytest

from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "test.db"))
    project_root = Path(__file__).resolve().parents[1]
    subprocess.run(
        [sys.executable, str(project_root / "init_db.py")],
        cwd=project_root,
        check=True,
        capture_output=True,
        text=True,
    )
    return app.test_client()


def body(**changes):
    return {"customerId": 1, "recipientId": 1, "amount": 100, **changes}


def test_health(client):
    assert client.get("/health").get_json() == {"status": "ok"}


def test_health_without_database(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "missing.db"))
    assert app.test_client().get("/health").status_code == 503


def test_create_then_get(client):
    created = client.post("/transfers", json=body())
    data = created.get_json()
    assert created.status_code == 201
    assert (data["fee"], data["total"], data["status"]) == ("3.00", "103.00", "PENDING")
    assert client.get(f"/transfers/{data['id']}").get_json() == data


@pytest.mark.parametrize("changes", [
    {"amount": 9.99}, {"amount": 1000.01}, {"amount": 10.001}, {"amount": "100"},
    {"amount": None}, {"customerId": 99}, {"customerId": True},
    {"recipientId": 3},  # belongs to customer 2
])
def test_create_invalid(client, changes):
    response = client.post("/transfers", json=body(**changes))
    assert response.status_code == 400
    assert response.get_json()["error"]


def test_create_bad_json(client):
    assert client.post("/transfers", data="{oops").status_code == 400


def test_get_missing(client):
    assert client.get("/transfers/999").status_code == 404
    assert client.get(f"/transfers/{10**30}").status_code == 404


def test_cancel(client):
    assert client.patch("/transfers/1/cancel").get_json()["status"] == "CANCELLED"
    assert client.patch("/transfers/1/cancel").status_code == 409  # already cancelled
    assert client.patch("/transfers/2/cancel").status_code == 409  # PAID
    assert client.patch("/transfers/999/cancel").status_code == 404


def test_list(client):
    rows = client.get("/customers/1/transfers").get_json()
    dates = [row["createdAt"] for row in rows]
    assert len(rows) == 5 and dates == sorted(dates, reverse=True)
    pending = client.get("/customers/1/transfers?status=PENDING").get_json()
    assert [row["id"] for row in pending] == [5, 1]
    assert client.get("/customers/1/transfers?status=NOPE").status_code == 400
    assert client.get("/customers/99/transfers").status_code == 404
