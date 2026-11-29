import pytest

import app as app_module
from database.db import init_db, seed_db

DEMO = {"email": "demo@example.com", "password": "demo1234"}


@pytest.fixture
def client(tmp_path):
    flask_app = app_module.app
    flask_app.config.update(TESTING=True, DATABASE=str(tmp_path / "test.db"))
    with flask_app.app_context():
        init_db()
        seed_db()
    yield flask_app.test_client()


def test_get_login_renders_form(client):
    body = client.get("/login").get_data(as_text=True)
    for s in ('name="email"', 'name="password"', 'action="/login"'):
        assert s in body


def test_demo_login_redirects_and_sets_session(client):
    r = client.post("/login", data=DEMO)
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/profile")
    with client.session_transaction() as s:
        assert s["user_id"]
        assert s["user_name"] == "Demo User"


def test_email_case_insensitive(client):
    r = client.post("/login", data={"email": "DEMO@Example.com", "password": DEMO["password"]})
    assert r.status_code == 302


def test_registered_user_can_login(client):
    client.post("/register", data={"name": "Al", "email": "al@example.com", "password": "secret123"})
    r = client.post("/login", data={"email": "al@example.com", "password": "secret123"})
    assert r.status_code == 302


def test_wrong_password_rejected(client):
    r = client.post("/login", data={**DEMO, "password": "nope-nope"})
    assert r.status_code == 401
    assert "Invalid email or password" in r.get_data(as_text=True)
    with client.session_transaction() as s:
        assert "user_id" not in s


def test_unknown_email_same_message(client):
    r = client.post("/login", data={"email": "no@example.com", "password": "whatever1"})
    assert r.status_code == 401
    assert "Invalid email or password" in r.get_data(as_text=True)


@pytest.mark.parametrize("data", [{"email": "", "password": "x"}, {"email": "a@b.co", "password": ""}])
def test_missing_fields(client, data):
    r = client.post("/login", data=data)
    assert r.status_code == 400
    assert "Please enter your email and password" in r.get_data(as_text=True)


def test_failed_login_keeps_email_not_password(client):
    r = client.post("/login", data={**DEMO, "password": "wrongpass1"})
    body = r.get_data(as_text=True)
    assert 'value="demo@example.com"' in body
    assert "wrongpass1" not in body


def test_navbar_when_logged_in(client):
    client.post("/login", data=DEMO)
    body = client.get("/").get_data(as_text=True)
    assert "Demo User" in body and "Sign out" in body
    assert "Get started" not in body


def test_login_page_redirects_when_logged_in(client):
    client.post("/login", data=DEMO)
    r = client.get("/login")
    assert r.status_code == 302 and r.headers["Location"].endswith("/profile")


def test_logout_clears_session(client):
    client.post("/login", data=DEMO)
    r = client.get("/logout")
    assert r.status_code == 302 and r.headers["Location"].endswith("/")
    with client.session_transaction() as s:
        assert "user_id" not in s
    assert "Sign in" in client.get("/").get_data(as_text=True)


def test_logout_when_anonymous(client):
    assert client.get("/logout").status_code == 302


def test_registered_message_still_shown(client):
    assert "Account created" in client.get("/login?registered=1").get_data(as_text=True)


def test_register_page_redirects_when_logged_in(client):
    client.post("/login", data=DEMO)
    for method in (client.get, client.post):
        r = method("/register")
        assert r.status_code == 302 and r.headers["Location"].endswith("/profile")
