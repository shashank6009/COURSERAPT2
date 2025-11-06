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


def test_end_to_end_sql_injection_and_xss_prevention(client):
    # Register normal user
    r = client.post("/register", json={"username": "eve", "email": "eve@example.com", "password": "password123"})
    assert r.status_code in (200, 201)

    # Try to login with SQL injection payload
    r = client.post("/login", json={"username": "eve' OR 1=1--", "password": "password123"})
    assert r.status_code == 401

    # Normal login
    r = client.post("/login", json={"username": "eve", "password": "password123"})
    assert r.status_code == 200

    # XSS attempt in submit
    attack = "<script>alert('x')</script><b>bold</b>"
    r = client.post("/submit", json={"data": attack})
    assert r.status_code == 200
    out = r.get_json()["received"]
    assert "<script>" not in out
    assert "&lt;" in out or "&amp;lt;" in out


