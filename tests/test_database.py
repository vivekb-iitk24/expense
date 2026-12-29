import sqlite3
from datetime import date

import pytest
from flask import Flask
from werkzeug.security import check_password_hash

from database.db import get_db, init_db, seed_db


@pytest.fixture
def database_app(tmp_path):
    app = Flask(__name__)
    app.config["DATABASE"] = str(tmp_path / "test.db")
    with app.app_context():
        init_db()
        yield app


def test_seed_db_inserts_demo_data_once(database_app):
    init_db()
    seed_db()
    seed_db()

    connection = get_db()
    try:
        user = connection.execute("SELECT * FROM users").fetchone()
        expenses = connection.execute("SELECT * FROM expenses").fetchall()
    finally:
        connection.close()

    assert user["name"] == "Demo User"
    assert user["email"] == "demo@spendly.com"
    assert check_password_hash(user["password_hash"], "demo123")
    assert len(expenses) == 8
    assert {expense["category"] for expense in expenses} == {
        "Food",
        "Transport",
        "Bills",
        "Health",
        "Entertainment",
        "Shopping",
        "Other",
    }

    today = date.today()
    for expense in expenses:
        expense_date = date.fromisoformat(expense["date"])
        assert (expense_date.year, expense_date.month) == (today.year, today.month)
        assert isinstance(expense["amount"], float)


def test_connections_enforce_foreign_keys_and_unique_email(database_app):
    seed_db()
    connection = get_db()
    try:
        assert connection.row_factory is sqlite3.Row
        assert connection.execute("PRAGMA foreign_keys").fetchone()[0] == 1

        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                """
                INSERT INTO users (name, email, password_hash)
                VALUES (?, ?, ?)
                """,
                ("Duplicate", "demo@spendly.com", "hash"),
            )

        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                """
                INSERT INTO expenses (user_id, amount, category, date)
                VALUES (?, ?, ?, ?)
                """,
                (999999, 1.0, "Food", "2026-01-01"),
            )
    finally:
        connection.close()
