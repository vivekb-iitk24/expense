import sqlite3
from calendar import monthrange
from datetime import date
from pathlib import Path

from flask import current_app
from werkzeug.security import generate_password_hash


DATABASE_PATH = Path(__file__).resolve().parent.parent / "expense_tracker.db"

_CATEGORIES = (
    "Food",
    "Transport",
    "Bills",
    "Health",
    "Entertainment",
    "Shopping",
    "Other",
)


def get_db() -> sqlite3.Connection:
    """Return a configured SQLite connection for the current application."""
    database_path = current_app.config.get("DATABASE", DATABASE_PATH)
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db() -> None:
    """Create the database tables if they do not already exist."""
    connection = get_db()
    try:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL
                    CHECK (category IN (
                        'Food', 'Transport', 'Bills', 'Health',
                        'Entertainment', 'Shopping', 'Other'
                    )),
                date TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
            """
        )
        connection.commit()
    finally:
        connection.close()


def seed_db() -> None:
    """Insert the demo account and expenses once for development."""
    connection = get_db()
    try:
        connection.execute("BEGIN IMMEDIATE")
        existing_user = connection.execute(
            "SELECT 1 FROM users LIMIT 1"
        ).fetchone()
        if existing_user is not None:
            connection.rollback()
            return

        cursor = connection.execute(
            """
            INSERT INTO users (name, email, password_hash)
            VALUES (?, ?, ?)
            """,
            (
                "Demo User",
                "demo@spendly.com",
                generate_password_hash("demo123"),
            ),
        )
        user_id = cursor.lastrowid

        sample_expenses = (
            (250.0, "Food"),
            (120.0, "Transport"),
            (950.0, "Bills"),
            (400.0, "Health"),
            (550.0, "Entertainment"),
            (1200.0, "Shopping"),
            (300.0, "Other"),
            (180.0, "Food"),
        )
        today = date.today()
        days_in_month = monthrange(today.year, today.month)[1]
        expenses = []
        for index, (amount, category) in enumerate(sample_expenses):
            day = 1 + index * (days_in_month - 1) // (len(sample_expenses) - 1)
            expense_date = date(today.year, today.month, day).isoformat()
            expenses.append((user_id, amount, category, expense_date))

        connection.executemany(
            """
            INSERT INTO expenses (user_id, amount, category, date)
            VALUES (?, ?, ?, ?)
            """,
            expenses,
        )
        connection.commit()
    finally:
        connection.close()
