import pytest
from werkzeug.security import check_password_hash

import app as app_module
from database.db import get_db, init_db, seed_db

VALID = {"name": "Alice Smith", "email": "alice@example.com", "password": "secret123"}


@pytest.fixture
def client(tmp_path):
    flask_app = app_module.app
    flask_app.config.update(TESTING=True, DATABASE=str(tmp_path / "test.db"))
    with flask_app.app_context():
        init_db()
        seed_db()
    yield flask_app.test_client()


def user_rows(email=None):
    with app_module.app.app_context():
        conn = get_db()
        try:
            if email:
                return conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchall()
            return conn.execute("SELECT * FROM users").fetchall()
        finally:
            conn.close()


def test_get_register_renders_form(client):
    r = client.get("/register")
    assert r.status_code == 200
    body = r.get_data(as_text=True)
    for field in ('name="name"', 'name="email"', 'name="password"', 'minlength="8"'):
        assert field in body


def test_valid_registration_creates_hashed_user_and_redirects(client):
    r = client.post("/register", data={**VALID, "name": "  Alice Smith  ", "email": "  Alice@Example.com "})
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/login?registered=1")
    rows = user_rows("alice@example.com")
    assert len(rows) == 1
    assert rows[0]["name"] == "Alice Smith"
    assert rows[0]["password_hash"] != VALID["password"]
    assert check_password_hash(rows[0]["password_hash"], VALID["password"])


def test_success_message_shown_on_login(client):
    r = client.post("/register", data=VALID, follow_redirects=True)
    assert r.status_code == 200
    assert "Account created" in r.get_data(as_text=True)


def test_duplicate_email_rejected(client):
    client.post("/register", data=VALID)
    r = client.post("/register", data=VALID)
    assert r.status_code == 400
    assert "An account with that email already exists" in r.get_data(as_text=True)
    assert len(user_rows("alice@example.com")) == 1


def test_duplicate_email_is_case_insensitive(client):
    client.post("/register", data={**VALID, "email": "A@x.com"})
    r = client.post("/register", data={**VALID, "email": "a@x.com"})
    assert r.status_code == 400
    assert "already exists" in r.get_data(as_text=True)
    assert len(user_rows("a@x.com")) == 1


@pytest.mark.parametrize(
    "overrides",
    [
        {"name": ""},
        {"name": "x" * 101},
        {"email": "bad"},
        {"email": "a@b"},
        {"password": "1234567"},
    ],
)
def test_invalid_input_rejected(client, overrides):
    before = len(user_rows())
    r = client.post("/register", data={**VALID, **overrides})
    assert r.status_code == 400
    assert 'class="auth-error"' in r.get_data(as_text=True)
    assert len(user_rows()) == before


def test_failed_submit_repopulates_fields_but_not_password(client):
    r = client.post("/register", data={**VALID, "password": "short1"})
    body = r.get_data(as_text=True)
    assert 'value="Alice Smith"' in body
    assert 'value="alice@example.com"' in body
    assert "short1" not in body


def test_integrity_error_race_handled(client, monkeypatch):
    client.post("/register", data=VALID)
    monkeypatch.setattr(app_module, "get_user_by_email", lambda email: None)
    r = client.post("/register", data=VALID)
    assert r.status_code == 400
    assert "already exists" in r.get_data(as_text=True)
    assert len(user_rows("alice@example.com")) == 1


def test_seeded_demo_user_unaffected_and_app_serves(client):
    client.post("/register", data=VALID)
    assert len(user_rows("demo@example.com")) == 1
    assert client.get("/").status_code == 200
