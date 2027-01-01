"""The database: one SQLite file. Python includes SQLite.

Set ORDER_DB to use another file. The default is data/shop.db, which Git ignores.
"""
import os
import sqlite3
from contextlib import contextmanager
from datetime import date
from pathlib import Path

from .data import ORDERS as SEED

SCHEMA = """
CREATE TABLE IF NOT EXISTS customers(
    id INTEGER PRIMARY KEY, name_enc BLOB, phone_enc BLOB, email_enc BLOB, address_enc BLOB);
CREATE TABLE IF NOT EXISTS orders(
    order_id TEXT PRIMARY KEY, customer_id INTEGER, item TEXT, status TEXT, due TEXT);
CREATE TABLE IF NOT EXISTS messages(
    id INTEGER PRIMARY KEY, received TEXT DEFAULT CURRENT_TIMESTAMP, source TEXT,
    original_enc BLOB, masked TEXT, kind TEXT, status TEXT);
CREATE TABLE IF NOT EXISTS mask_tokens(message_id INTEGER, token TEXT, value_enc BLOB);
CREATE TABLE IF NOT EXISTS drafts(
    message_id INTEGER PRIMARY KEY, reply_enc BLOB, reply_masked TEXT, warnings TEXT,
    written_by TEXT, sent_out TEXT, would_auto INTEGER);
CREATE TABLE IF NOT EXISTS decisions(
    id INTEGER PRIMARY KEY, message_id INTEGER UNIQUE, decision TEXT, who TEXT,
    at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS audit_log(
    id INTEGER PRIMARY KEY, at TEXT DEFAULT CURRENT_TIMESTAMP, who TEXT,
    event TEXT, message_id INTEGER, detail TEXT);
CREATE TABLE IF NOT EXISTS users(name TEXT PRIMARY KEY, role TEXT, salt BLOB, password_hash BLOB);
CREATE TRIGGER IF NOT EXISTS decisions_no_update BEFORE UPDATE ON decisions
    BEGIN SELECT RAISE(ABORT, 'decisions cannot be changed'); END;
CREATE TRIGGER IF NOT EXISTS decisions_no_delete BEFORE DELETE ON decisions
    BEGIN SELECT RAISE(ABORT, 'decisions cannot be deleted'); END;
CREATE TRIGGER IF NOT EXISTS audit_no_update BEFORE UPDATE ON audit_log
    BEGIN SELECT RAISE(ABORT, 'the audit log cannot be changed'); END;
CREATE TRIGGER IF NOT EXISTS audit_no_delete BEFORE DELETE ON audit_log
    BEGIN SELECT RAISE(ABORT, 'the audit log cannot be deleted'); END;
"""


def path():
    default = Path(__file__).resolve().parent.parent / "data" / "shop.db"
    return Path(os.environ.get("ORDER_DB") or default)


@contextmanager
def connect():
    """Open the database, create missing tables, and save on success."""
    file = path()
    file.parent.mkdir(parents=True, exist_ok=True)
    new = not file.exists()
    connection = sqlite3.connect(file, timeout=10)
    connection.row_factory = sqlite3.Row
    try:
        if new:
            connection.executescript(SCHEMA)
        with connection:
            yield connection
    finally:
        connection.close()


def seed_orders(connection):
    """Made-up orders. Dates are counted from today, so the demo always works."""
    for customer, (number, order) in enumerate(SEED.items(), 1):
        due = date.today() + (order["due"] - date.today())
        connection.execute("INSERT OR REPLACE INTO orders VALUES(?,?,?,?,?)",
                           (number, customer, order["item"], order["status"], due.isoformat()))


class Orders:
    """Looks like a dictionary of orders, but reads the database."""

    def get(self, order_id, default=None):
        with connect() as connection:
            row = connection.execute("SELECT * FROM orders WHERE order_id=?",
                                     (order_id,)).fetchone()
            if row is None and order_id in SEED:
                seed_orders(connection)
                row = connection.execute("SELECT * FROM orders WHERE order_id=?",
                                         (order_id,)).fetchone()
        if row is None:
            return default
        return {"item": row["item"], "status": row["status"],
                "due": date.fromisoformat(row["due"])}
