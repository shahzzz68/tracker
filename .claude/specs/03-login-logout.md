# Spec: Login and Logout

## Overview
Implement session-based authentication so registered users can sign in and out of Spendly. `GET /login` currently only renders `login.html` and `/logout` is a placeholder string. This step adds the `POST /login` handler (verify credentials with werkzeug, store the user in the Flask session, redirect), a real `/logout` that clears the session, and a session-aware navbar. It builds directly on registration (Step 2), which redirects to `/login`, and is the gate for every logged-in feature that follows (profile, expenses).

## Depends on
- Step 1 — Database setup (`users` table, `get_db()`)
- Step 2 — Registration (`create_user`, `get_user_by_email`, `/login?registered=1` redirect)

## Routes
- `GET /login` — render the sign-in form (already exists); if already logged in, redirect to `/profile` — public
- `POST /login` — validate credentials; on success set the session and redirect to `/profile`; on failure re-render the form with an error and status 401 (400 for missing fields) — public
- `GET /logout` — clear the session and redirect to `/` (landing) — public (no-op if not logged in)

No other new routes. `/profile` stays a placeholder until Step 4.

## Database changes
No database changes. `get_user_by_email(email)` already exists in `database/db.py` and returns `id`, `name`, `email`, `password_hash`.

## Templates
- **Create:** none
- **Modify:**
  - `templates/login.html` — change form `action` to `{{ url_for('login') }}`; repopulate `email` after a failed submit (never the password); keep the existing `{% if error %}` and `{% if registered %}` blocks
  - `templates/base.html` — navbar: when `session.user_id` is set, show the user's name and a "Sign out" link (`url_for('logout')`) instead of "Sign in" / "Get started"; otherwise keep the current links

## Files to change
- `app.py` — set `app.secret_key` (read from the `SECRET_KEY` env var with a dev fallback); change `/login` to `methods=["GET", "POST"]`; implement `/logout`; add the login logic
- `templates/login.html` — as above
- `templates/base.html` — as above
- `static/css/style.css` — only if the navbar user/sign-out element needs styling (use existing CSS variables)

## Files to create
- `tests/test_login.py` — pytest tests for login and logout

## New dependencies
No new dependencies. Flask's built-in `session` is used.

## Behaviour and validation rules
- `email`: trimmed and lowercased before lookup
- `password`: required, never trimmed
- Verify with `werkzeug.security.check_password_hash` against `password_hash`
- Unknown email and wrong password must show the same generic message ("Invalid email or password") so account existence is not leaked
- Empty email or password: show "Please enter your email and password."
- On success: `session.clear()` first, then store `user_id` and `user_name`, then redirect
- Logout clears the entire session
- Only store the user id and name in the session — never the hash or password

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug (verify with `check_password_hash`)
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Never log or re-render the plain-text password
- Close DB connections in a `finally` block, matching the existing `db.py` style
- Do not add a `next` redirect parameter (avoids open-redirect risk; out of scope)
- Keep other placeholder routes (`/profile`, `/expenses/...`) unchanged

## Definition of done
- [ ] Logging in as the seeded demo user (`demo@example.com` / `demo1234`) redirects to `/profile`
- [ ] A user created through `/register` can log in with the same credentials
- [ ] Email login is case-insensitive (`DEMO@Example.com` works)
- [ ] Wrong password and unknown email both show "Invalid email or password" and do not log in
- [ ] Empty email or password shows a clear error and does not log in
- [ ] After a failed attempt the email field keeps its value; the password field is empty
- [ ] While logged in, the navbar shows the user's name and "Sign out" instead of "Sign in" / "Get started"
- [ ] Visiting `/login` while logged in redirects to `/profile`
- [ ] Clicking "Sign out" clears the session, redirects to `/`, and the navbar shows "Sign in" again
- [ ] After logout, the session cookie no longer identifies the user
- [ ] The `/register?` → `/login?registered=1` success message still appears
- [ ] The app starts without errors
- [ ] `pytest tests/test_login.py` passes
