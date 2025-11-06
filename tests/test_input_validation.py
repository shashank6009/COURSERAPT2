import os
import tempfile
import pytest

from flask import Flask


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


def test_sql_injection_payload_rejected_in_register(client):
    payload = {"username": "attacker", "email": "a@example.com", "password": "secretsecret"}
    r = client.post("/register", json=payload)
    assert r.status_code in (200, 201)

    inj = {"username": "attacker' OR 1=1--", "password": "secretsecret"}
    r = client.post("/login", json=inj)
    assert r.status_code == 401


def test_xss_is_escaped_in_submit(client):
    # Create user and login
    r = client.post("/register", json={"username": "u1", "email": "u1@example.com", "password": "password123"})
    assert r.status_code in (200, 201)
    r = client.post("/login", json={"username": "u1", "password": "password123"})
    assert r.status_code == 200

    xss = "<script>alert(\"XSS\")</script>hello"
    r = client.post("/submit", json={"data": xss})
    assert r.status_code == 200
    body = r.get_json()
    assert "<script>" not in body["received"]
    assert "&lt;" in body["received"] or "&amp;lt;" in body["received"]


