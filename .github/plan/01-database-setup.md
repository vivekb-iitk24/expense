

# Implementation Plan: Database Setup

## Goal

Replace the `database/db.py` scaffold with a SQLite data layer and initialize/seed it during Flask app startup, following `.github/specs/01-database-setup.md`. Keep all existing routes and their behavior unchanged.

## Current state

- `database/db.py` only documents the expected helpers; it contains no implementation.
- `app.py` creates the Flask app and defines the current routes, but does not configure or initialize a database.
- The spec requests `users` and `expenses` tables, a one-time demo seed, parameterized SQL, and foreign-key enforcement.
- The schema section in the spec is blank. The minimum implied fields are `users(id, name, email, password_hash)` and `expenses(id, user_id, amount, category, date)`. Confirm whether expenses need additional fields (such as a title/description) before implementation; do not infer them silently.
- No existing Python test files were found.

## Implementation steps

1. **Implement database connection handling in `database/db.py`.**
   - Use Python's `sqlite3` and a stable path to the ignored `expense_tracker.db` file so behavior does not depend on the process working directory.
   - Implement `get_db()` to return a SQLite connection with `sqlite3.Row` row access and `PRAGMA foreign_keys = ON` enabled on every connection.
   - Keep SQL values parameterized; do not build SQL by formatting user or seed data into query strings.

2. **Create the schema in `init_db()`.**
   - Create `users` and `expenses` using `CREATE TABLE IF NOT EXISTS`.
   - Apply an integer primary key to each table, a unique constraint on user email, and a foreign key from each expense to its user.
   - Store the password hash, `amount` as `REAL`, category, and date in `YYYY-MM-DD` form.
   - Define the exact columns and constraints after resolving the spec's missing schema details; keep categories restricted to the seven listed values if that is intended as a database-level constraint.
   - Commit schema creation and ensure repeated calls are safe.

3. **Implement idempotent development seeding in `seed_db()`.**
   - Return without inserting anything when `users` already contains a row.
   - Otherwise insert the demo user with `generate_password_hash("demo123")`, then insert exactly eight expenses linked to that user.
   - Include all seven fixed categories, with dates valid for the current month in `YYYY-MM-DD` format and amounts represented as floats.
   - Use parameterized inserts and commit the seed data.

4. **Initialize the database in `app.py`.**
   - Import `get_db`, `init_db`, and `seed_db` from `database.db`.
   - Within `app.app_context()`, call `init_db()` followed by `seed_db()` before the app serves routes.
   - Do not alter placeholder route behavior.

5. **Verify the implementation.**
   - Run the available test suite (`python -m pytest`); add focused database tests if the implementation scope permits creating test files.
   - Verify repeated initialization and seeding do not duplicate data.
   - Verify row access, password hashing, the expected demo records/categories, and valid date formatting.
   - Verify duplicate email and invalid user foreign keys raise SQLite integrity errors, and that foreign keys are enabled on newly returned connections.
   - Start the app and confirm startup succeeds and creates the database.

## Files

- Change: `database/db.py`
- Change: `app.py`
- Potential tests: add focused tests only if permitted; the spec lists no files to create.

## Open specification detail

The spec describes both tables but does not enumerate their columns. Before implementation, confirm whether the minimum implied fields above are sufficient, especially whether each expense requires a title or description.
