# Support desk with a database and a security gate

> Use made-up data only, until a security review has passed.

![The desk: dashboard, masked message and draft](images/13-secure-desk.png)

## Start

```
pip install -r requirements-secure.txt
python desk.py
```

Or choose **10** in the `run.bat` menu. On the first start, two users are made and their passwords are shown **once** in the black window:

| User | Role | Can do |
|---|---|---|
| `agent` | agent | See masked data, approve, reject |
| `boss` | supervisor | The same, and see real values (recorded) |

Lost a password? `python desk.py user boss supervisor` sets a new one.

With Docker: `docker compose up --build`, then `docker compose logs desk` to read the passwords, and open http://localhost:8080.

## Five-minute demo

1. Sign in as `agent`.
2. Send: `I am Ravi Kumar, phone 9876500002, refund order 1002 please`.
3. Show the masked message, and that the real name and phone are not on the screen.
4. Send: `My Aadhaar is 2345 6789 0123, check order 1001`. The gate blocks it.
5. Sign in as `boss`, open a message, press **Show real values**, and show the audit log.

## Which brain writes the reply

Simple order-status questions are always answered inside the company. Others go to the brain set in `ORDER_BRAIN`:

| Value | Brain | Setup |
|---|---|---|
| `local` (default) | Ollama on this computer | Install Ollama, pull a model, set `OLLAMA_MODEL` if it is not `qwen3.5:4b` |
| `claude` | Claude API, masked text only | `pip install -r requirements.txt`, set `ANTHROPIC_API_KEY` |
| `offline` | Our own model only | Nothing |

If the LLM is not available, our offline model writes the reply.

## Other commands

| Command | What it does |
|---|---|
| `python desk.py intake file.csv` | Adds messages from a CSV file with a column `message` |
| `python desk.py backup` | Saves an encrypted copy in `data/backups/` |
| `python desk.py restore FILE` | Brings a backup back |
| `python desk.py purge 30` | Deletes personal text of messages closed and older than 30 days |

Backup and purge do not run by themselves. Add them to Windows Task Scheduler or cron.

## Where data is

`data/shop.db` is the database. `data/secret.key` is the encryption key. Git ignores both. Keep a copy of the key in a safe place: without it, data and backups cannot be read. Anyone who has both files can read the data.

## Practice mode

The desk marks replies that **could** be automatic, and counts how often people approved them. Nothing is ever sent.

## What the gate cannot do

- It uses pattern rules. A name that is not in the customer records and is not introduced with "my name is" can get through. For example, "i am zara khan" is not masked.
- Addresses written in unusual ways can be missed.
- Use `local` or `offline` when this matters.
- Logins use plain HTTP on this computer only. A server for a team needs HTTPS and a security review.

## Not built yet

PostgreSQL, the Presidio library, HTTPS, a test server and a live server, and real email.

The Claude and Ollama connections are tested with stand-ins, not with a real model.
