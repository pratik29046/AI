"""The support desk with a database and a security gate.

  python desk.py                    open the review desk
  python desk.py intake FILE.csv    read messages from a CSV file (column: message)
  python desk.py backup             save an encrypted copy of the database
  python desk.py restore FILE       bring a backup back
  python desk.py purge [DAYS]       delete old personal text
  python desk.py user NAME ROLE     add a user or set a new password

Use made-up data only, until a security review has passed.
"""
import csv
import getpass
import logging
import os
import sqlite3
import sys
import tempfile
import webbrowser
from datetime import datetime
from pathlib import Path

from order_helper import db, pipeline, users, vault
from order_helper.server import make_server

SAMPLE = Path(__file__).resolve().parent / "samples" / "messages.csv"


def intake(file):
    pipeline.setup()
    with open(file, encoding="utf-8-sig", newline="") as source:
        rows = csv.DictReader(source)
        if "message" not in (rows.fieldnames or []):
            raise SystemExit("The CSV file needs a column called: message")
        done = bad = 0
        for row in rows:
            try:
                pipeline.process(row["message"] or "", source="csv", who="intake")
                done += 1
            except ValueError:
                bad += 1
    print(f"{done} messages added, {bad} skipped. They wait for a person.")
    return done, bad


def backup(folder=None):
    folder = Path(folder or db.path().parent / "backups")
    folder.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as temp:
        copy = Path(temp) / "copy.db"
        source, target = sqlite3.connect(db.path()), sqlite3.connect(copy)
        source.backup(target)
        source.close()
        target.close()
        out = folder / f"shop-{datetime.now():%Y%m%d-%H%M%S}.backup"
        out.write_bytes(vault.lock_bytes(copy.read_bytes()))
    print(f"Encrypted backup saved: {out}")
    return out


def restore(file):
    data = vault.unlock_bytes(Path(file).read_bytes())  # fails if the key is wrong
    temp = db.path().with_suffix(".restoring")
    temp.write_bytes(data)
    os.replace(temp, db.path())
    print("Database restored.")


def main(args):
    command = args[0] if args else "serve"
    if command == "intake":
        intake(args[1] if len(args) > 1 else SAMPLE)
    elif command == "backup":
        backup()
    elif command == "restore" and len(args) > 1:
        restore(args[1])
    elif command == "purge":
        pipeline.setup()
        print(f"{pipeline.purge(*args[1:2])} old messages cleaned.")
    elif command == "user" and len(args) > 2:
        users.add(args[1], args[2], getpass.getpass("New password: "))
        print("Saved.")
    elif command == "serve":
        logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
        port = int(os.environ.get("DESK_PORT", 8080))
        server = make_server(port)
        for name, password in users.first_users().items():
            print(f"NEW USER {name}  password: {password}   (shown only once, write it down)")
        print(f"Desk: http://127.0.0.1:{port}   Press Ctrl+C to stop.")
        if not os.environ.get("DESK_HOST"):
            webbrowser.open(f"http://127.0.0.1:{port}")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
