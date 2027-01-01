"""Logins. Passwords are stored only as slow, salted hashes."""
import hashlib
import hmac
import os
import secrets

from . import db

ROLES = ("agent", "supervisor")


def _hash(password, salt):
    return hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)


def add(name, role, password):
    if role not in ROLES:
        raise ValueError(f"Role must be one of {ROLES}")
    if len(password) < 10:
        raise ValueError("Use at least 10 letters for a password")
    salt = os.urandom(16)
    with db.connect() as connection:
        connection.execute("INSERT OR REPLACE INTO users VALUES(?,?,?,?)",
                           (name, role, salt, _hash(password, salt)))


def check(name, password):
    """Return the role, or None."""
    with db.connect() as connection:
        row = connection.execute("SELECT * FROM users WHERE name=?", (name,)).fetchone()
    if row and hmac.compare_digest(row["password_hash"], _hash(password, row["salt"])):
        return row["role"]
    return None


def first_users():
    """On the first start, make two users with random passwords and show them once."""
    with db.connect() as connection:
        if connection.execute("SELECT 1 FROM users").fetchone():
            return {}
    made = {}
    for name, role in (("agent", "agent"), ("boss", "supervisor")):
        made[name] = secrets.token_urlsafe(12)
        add(name, role, made[name])
    return made
