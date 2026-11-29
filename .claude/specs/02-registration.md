# Spec: Registration

## Overview
Implement user registration so new visitors can create a Spendly account. The `GET /register` route currently only renders `register.html`; this step adds the `POST /register` handler that validates the form, hashes the password, inserts the user into the `users` table, and redirects to the login page. It is the first feature built on top of the Step 1 data layer and is a prerequisite for login (Step 3) and every logged-in feature after it.

## Depends on
- Step 1 — Database setup (`users` table, `get_db()`, `init_db()`)

## Routes
- `GET /register` — render the registration form (already exists) — public
- `POST /register` — validate input, create the user, redirect to `/login` on success; re-render the form with an error on failure — public

No other new routes.

## Database changes
No database changes. The existing `users` table already has `name`, `email` (UNIQUE), `password_hash` and `created_at`. Helper functions are added to `database/db.py` for creating and looking up users (see Files to change).

## Templates
- **Create:** none
- **Modify:**
  - `templates/register.html` — repopulate `name` and `email` after a failed submit (never the password); add `minlength="8"` to the password input; keep the existing `{% if error %}` block for error display
  - `templates/login.html` — show a success message after registration (e.g. via `?registered=1` query arg or a flashed message)
  - `templates/base.html` — only if flashed messages are used: render them above `{% block content %}`

## Files to change
- `app.py` — change `/register` to `methods=["GET", "POST"]`, add validation and insert logic; set `app.secret_key` if flash messages are used
- `database/db.py` — add `create_user(name, email, password)` and `get_user_by_email(email)`
- `templates/register.html` — as above
- `templates/login.html` — success message
- `static/css/style.css` — only if a success-message style is needed (use existing CSS variables)

## Files to create
- `tests/test_registration.py` — pytest tests for the registration flow

## New dependencies
No new dependencies.

## Validation rules
- `name`: required, trimmed, 1–100 characters
- `email`: required, trimmed, lowercased before storage and lookup, must contain `@` and a `.` after it
- `password`: required, minimum 8 characters
- Duplicate email: show "An account with that email already exists" (check via lookup and also catch `sqlite3.IntegrityError` to cover races)
- On any failure: re-render the form with an error message; do not insert anything

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug (`generate_password_hash`, same method as `seed_db`)
- Never store, log, or re-render the plain-text password
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Close DB connections in a `finally` block, matching the existing `db.py` style
- Do not log the user in on registration; that belongs to Step 3
- Keep `/login`, `/logout` and other placeholder routes unchanged

## Definition of done
- [ ] `GET /register` renders the form with name, email and password fields
- [ ] Submitting valid details creates a row in `users` with a hashed password (not plain text)
- [ ] After successful registration the browser is redirected to `/login` and a success message is shown
- [ ] Registering with an email that already exists shows an error and creates no second row
- [ ] Email matching is case-insensitive (`A@x.com` and `a@x.com` count as the same account)
- [ ] Empty name, invalid email, or password shorter than 8 characters each show a clear error and create no row
- [ ] After a failed submit the name and email fields keep their values; the password field is empty
- [ ] The seeded demo user is unaffected and the app still starts without errors
- [ ] `pytest tests/test_registration.py` passes
