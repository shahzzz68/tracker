---
description: Insert a new test user (with sample expenses) into expense_tracker.db
argument-hint: [name] [email]
---
Add a test user to the SQLite database at `expense_tracker.db` using the
schema and helpers in `database/db.py`.

- Name: $1 (default: a random realistic name)
- Email: $2 (default: derived from the name, @example.com); refuse if it already exists
- Password: hash "password123" with werkzeug `generate_password_hash(method="pbkdf2:sha256")`
- Add 5–10 sample expenses across the existing categories, dated within the last 30 days
- Don't modify `seed_db()` or the schema; write a one-off script in the scratchpad and run it with the project venv
- Finish by printing the new user's id, email, password and expense count
