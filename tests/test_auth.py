import os
import pytest


def make_app(tmp_path):
    os.environ["SAFEVAULT_DB"] = str(tmp_path / "test.db")
    from app import app as flask_app
    return flask_app


@pytest.fixture()
def client(tmp_path):
    app = make_app(tmp_path)
    app.config.update({"TESTING": True})
    with app.test_client() as client:
        yield client


def test_successful_and_failed_login(client):
    r = client.post("/register", json={"username": "alice", "email": "alice@example.com", "password": "password123"})
    assert r.status_code in (200, 201)

    ok = client.post("/login", json={"username": "alice", "password": "password123"})
    assert ok.status_code == 200

    bad = client.post("/login", json={"username": "alice", "password": "wrong"})
    assert bad.status_code == 401


def test_admin_rbac(client):
    # Create admin manually by direct DB change to keep API simple
    from src import db
    from src.auth import create_user

    create_user("admin", "admin@example.com", "password123", role="admin")

    r = client.post("/login", json={"username": "admin", "password": "password123"})
    assert r.status_code == 200

    r = client.get("/admin")
    assert r.status_code == 200
    assert r.get_json()["message"] == "Welcome, admin"

    # Non-admin forbidden
    r = client.post("/register", json={"username": "bob", "email": "bob@example.com", "password": "password123"})
    assert r.status_code in (200, 201)
    r = client.post("/login", json={"username": "bob", "password": "password123"})
    assert r.status_code == 200
    r = client.get("/admin")
    assert r.status_code == 403


