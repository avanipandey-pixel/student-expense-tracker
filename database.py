"""All SQL lives here. The ? placeholders prevent SQL injection."""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "tracker.db"


def run(sql, values=()):
    """Run one query, save the change and return any rows."""
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    try:
        with conn:  # commit on success, roll back on error
            return conn.execute(sql, values).fetchall()
    finally:
        conn.close()


def create_tables():
    run("""CREATE TABLE IF NOT EXISTS expenses (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               amount REAL NOT NULL CHECK (amount > 0),
               date TEXT NOT NULL,
               category TEXT NOT NULL,
               description TEXT)""")
    # One budget per month, such as '2026-12'
    run("""CREATE TABLE IF NOT EXISTS budgets (
               month TEXT PRIMARY KEY,
               amount REAL NOT NULL CHECK (amount > 0))""")


def add_expense(amount, date, category, description):
    run("INSERT INTO expenses (amount, date, category, description) VALUES (?, ?, ?, ?)",
        (amount, date, category, description))


def get_expenses():
    return run("SELECT id, amount, date, category, description "
               "FROM expenses ORDER BY date DESC, id DESC")


def update_expense(expense_id, amount, date, category, description):
    run("UPDATE expenses SET amount = ?, date = ?, category = ?, description = ? WHERE id = ?",
        (amount, date, category, description, expense_id))


def delete_expense(expense_id):
    run("DELETE FROM expenses WHERE id = ?", (expense_id,))


def set_budget(month, amount):
    # Insert, or replace the old budget for the same month
    run("INSERT OR REPLACE INTO budgets (month, amount) VALUES (?, ?)", (month, amount))


def get_budget(month):
    rows = run("SELECT amount FROM budgets WHERE month = ?", (month,))
    return rows[0][0] if rows else 0.0
