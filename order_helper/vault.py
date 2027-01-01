"""Encryption for personal data. Needs: pip install -r requirements-secure.txt

The key comes from the ORDER_KEY variable, or from a file beside the database.
Keep the key safe and out of Git. Without it the data cannot be read.
"""
import os

from cryptography.fernet import Fernet

from . import db


def _key():
    if os.environ.get("ORDER_KEY"):
        return os.environ["ORDER_KEY"].encode()
    file = db.path().with_name("secret.key")
    if not file.exists():
        file.parent.mkdir(parents=True, exist_ok=True)
        with os.fdopen(os.open(file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as out:
            out.write(Fernet.generate_key())
    return file.read_bytes()


def lock(text):
    return Fernet(_key()).encrypt(text.encode())


def unlock(data):
    return Fernet(_key()).decrypt(data).decode() if data else ""


def lock_bytes(data):
    return Fernet(_key()).encrypt(data)


def unlock_bytes(data):
    return Fernet(_key()).decrypt(data)
