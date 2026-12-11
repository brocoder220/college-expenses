import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "expenses.db")


def _connect():
    """Return a connection to the SQLite database."""
    return sqlite3.connect(DB_PATH)


def init_db():
    """Create the expenses table if it doesn't already exist."""
    conn = _connect()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            amount   REAL    NOT NULL,
            category TEXT    NOT NULL,
            date     TEXT    NOT NULL,
            note     TEXT    DEFAULT ''
        )
    """)
    conn.commit()
    conn.close()


def add_expense(amount, category, date, note):
    """Insert a single expense row."""
    conn = _connect()
    conn.execute(
        "INSERT INTO expenses (amount, category, date, note) VALUES (?, ?, ?, ?)",
        (amount, category, date, note),
    )
    conn.commit()
    conn.close()


def get_expenses(month=None, year=None, category=None):
    """
    Return all expense rows, newest first.
    Optionally filter by month (1-12), year (e.g. 2026), and/or category.
    Each row: (id, amount, category, date, note)
    """
    conn = _connect()
    query = "SELECT id, amount, category, date, note FROM expenses WHERE 1=1"
    params = []

    if month:
        query += " AND strftime('%m', date) = ?"
        params.append(f"{int(month):02d}")
    if year:
        query += " AND strftime('%Y', date) = ?"
        params.append(str(year))
    if category:
        query += " AND LOWER(category) = LOWER(?)"
        params.append(category)

    query += " ORDER BY date DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return rows


def delete_expense(expense_id):
    """Delete the row with the given id."""
    conn = _connect()
    conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    conn.commit()
    conn.close()


def get_monthly_total(month, year):
    """Return the sum of all expenses for the given month/year (0 if none)."""
    conn = _connect()
    row = conn.execute(
        "SELECT COALESCE(SUM(amount), 0) FROM expenses "
        "WHERE strftime('%m', date) = ? AND strftime('%Y', date) = ?",
        (f"{int(month):02d}", str(year)),
    ).fetchone()
    conn.close()
    return row[0]


def get_category_totals():
    """Return (category, total) pairs for ALL expenses, sorted by total descending."""
    conn = _connect()
    rows = conn.execute(
        "SELECT category, SUM(amount) as total FROM expenses "
        "GROUP BY category ORDER BY total DESC"
    ).fetchall()
    conn.close()
    return rows
