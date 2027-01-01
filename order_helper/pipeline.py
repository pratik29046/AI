"""One customer message, from arrival to a draft that waits for a person.

1 arrive  2 save encrypted  3 gate in (mask)  4 offline model sorts
5 gate out, then LLM if needed  6 restore and check  7 person decides  8 record
Nothing is ever sent to a customer.
"""
import json
import logging
import os
import re

from . import db, gate, llm, vault
from .agent import draft_reply, save_reply
from .checks import check_reply
from .offline import model
from .offline.client import OfflineClient, REPLIES
from .tools import get_late_policy, get_order

log = logging.getLogger("desk")
SURE_FOR_AUTO = 0.8
CUSTOMERS = [("Asha Patil", "9876500001", "asha@example.com", "12 Lake Road, Pune"),
             ("Ravi Kumar", "9876500002", "ravi@example.com", "4 Hill Street, Mumbai"),
             ("Meera Shah", "9876500003", "meera@example.com", "8 Park Lane, Nashik")]


def setup():
    """Create the database with made-up customers and orders."""
    with db.connect() as connection:
        db.seed_orders(connection)
        if not connection.execute("SELECT 1 FROM customers").fetchone():
            for number, person in enumerate(CUSTOMERS, 1):
                connection.execute("INSERT INTO customers VALUES(?,?,?,?,?)",
                                   (number, *[vault.lock(value) for value in person]))


def audit(connection, who, event, message_id=None, detail=""):
    """detail must never hold personal data."""
    connection.execute("INSERT INTO audit_log(who,event,message_id,detail) VALUES(?,?,?,?)",
                       (who, event, message_id, detail))
    log.info("%s by=%s message=%s %s", event, who, message_id, detail)


def known_values(connection):
    known = []
    for row in connection.execute("SELECT * FROM customers"):
        name = vault.unlock(row["name_enc"])
        known += [("NAME", name), *[("NAME", part) for part in name.split()],
                  ("PHONE", vault.unlock(row["phone_enc"])),
                  ("EMAIL", vault.unlock(row["email_enc"])),
                  ("ADDRESS", vault.unlock(row["address_enc"]))]
    return known


def gather_facts(number):
    """Our code looks up the order inside the company."""
    steps = []
    if number:
        order = get_order(number)
        steps.append(("get_order", {"order_id": number}, order))
        if order.get("days_late", 0) > 0:
            steps.append(("get_late_policy", {"days_late": order["days_late"]},
                          get_late_policy(order["days_late"])))
    return steps


def masked_facts(steps, token):
    """The order facts for the LLM, with the order number swapped for its token."""
    facts = json.dumps([result for _, _, result in steps])
    if steps:
        facts = facts.replace(steps[0][1]["order_id"], token)
    return facts


def process(text, source="web", brain=None, who="system"):
    """Handle one message and return its id."""
    brain = brain or os.environ.get("ORDER_BRAIN", "local")
    text = gate.scrub(text.strip())
    if not text:
        raise ValueError("The message is empty")
    if len(text) > 2000:
        raise ValueError("Please use fewer than 2000 letters")
    with db.connect() as connection:
        known = known_values(connection)
    masked, tokens = gate.mask(text, known)
    # Our model and rules never need names or phone numbers.
    plain = gate.without_personal_data(masked, tokens)
    chosen = gate.order_token(masked, tokens)
    kind, sure = model.classify(plain)
    blocked = gate.blockers(text)
    sent_out, written_by, events = "", "offline model", []
    try:
        steps = gather_facts(tokens.get(chosen, ""))
    except OSError:
        steps = [("get_order", {"order_id": tokens[chosen]},
                  {"error": "The order system is not available"})]
    found = bool(steps) and "error" not in steps[0][2]
    simple = kind == "order" and sure >= 0.5

    draft = ""
    if blocked:
        draft = REPLIES["person"]
        events.append(("gate blocked", ", ".join(blocked)))
    elif brain in llm.BRAINS and not simple:
        facts = masked_facts(steps, chosen)
        prompt = f"Facts:\n{facts}\n\nCustomer message:\n{masked}"
        problems = gate.leaks(masked, known)
        if any(value and re.search(rf"(?<!\w){re.escape(value)}(?!\w)", facts, re.IGNORECASE)
               for _, value in known):
            problems.append("customer detail")
        if problems:
            draft, blocked = REPLIES["person"], problems
            events.append(("gate blocked", ", ".join(problems)))
        else:
            events.append((f"sent to {brain} LLM", "masked text only"))
            sent_out = prompt
            try:
                draft = gate.unmask(llm.BRAINS[brain](prompt).strip(), tokens)
                written_by = f"{brain} LLM"
            except Exception as error:  # not running, no key, no internet
                events.append((f"{brain} LLM failed", type(error).__name__))
    if not draft:
        draft, _, _ = draft_reply(OfflineClient(), plain, show=False)

    warnings = [] if blocked else check_reply(plain, draft, steps)
    # Practice mode: only marks what could be automatic. Nothing is sent.
    would_auto = (not blocked and not warnings and found and kind == "order"
                  and sure >= SURE_FOR_AUTO and written_by == "offline model"
                  and set(tokens) <= {"ORDER_1"})
    status = "blocked" if blocked else "waiting"
    mine = [(token.rsplit("_", 1)[0], value) for token, value in tokens.items()
            if not token.startswith("ORDER_")]
    draft_masked, _ = gate.mask(draft, known + mine, keep_dates=True)
    with db.connect() as connection:
        message_id = connection.execute(
            "INSERT INTO messages(source,original_enc,masked,kind,status) VALUES(?,?,?,?,?)",
            (source, vault.lock(text), masked, kind, status)).lastrowid
        for token, value in tokens.items():
            connection.execute("INSERT INTO mask_tokens VALUES(?,?,?)",
                               (message_id, token, vault.lock(value)))
        connection.execute("INSERT INTO drafts VALUES(?,?,?,?,?,?,?)",
                           (message_id, vault.lock(draft), draft_masked, json.dumps(warnings),
                            written_by, sent_out, int(would_auto)))
        audit(connection, who, "message received", message_id, source)
        for event, detail in events:
            audit(connection, who, event, message_id, detail)
    return message_id


def decide(message_id, decision, user):
    """A person approves or rejects. It can be done only once."""
    if decision not in ("approved", "rejected"):
        raise ValueError("Unknown decision")
    with db.connect() as connection:
        changed = connection.execute(
            "UPDATE messages SET status=? WHERE id=? AND status IN ('waiting','blocked')",
            (decision, message_id)).rowcount
        if not changed:
            raise ValueError("This message was already handled")
        connection.execute("INSERT INTO decisions(message_id,decision,who) VALUES(?,?,?)",
                           (message_id, decision, user))
        if decision == "approved":
            row = connection.execute("SELECT reply_enc FROM drafts WHERE message_id=?",
                                     (message_id,)).fetchone()
            save_reply(vault.unlock(row["reply_enc"]))
        # The token list is needed only while the message is open.
        connection.execute("DELETE FROM mask_tokens WHERE message_id=?", (message_id,))
        audit(connection, user, decision, message_id)


def view(message_id):
    """What anyone signed in may see: masked data only."""
    with db.connect() as connection:
        row = connection.execute(
            "SELECT m.id, m.received, m.source, m.masked, m.kind, m.status, d.reply_masked, "
            "d.warnings, d.written_by, d.sent_out, d.would_auto, "
            "hex(substr(m.original_enc,1,24)) AS stored FROM messages m "
            "JOIN drafts d ON d.message_id=m.id WHERE m.id=?", (message_id,)).fetchone()
    if row is None:
        raise ValueError("No such message")
    return {**dict(row), "warnings": json.loads(row["warnings"])}


def reveal(message_id, user, role):
    """Real values. Supervisors only, and every look is recorded."""
    with db.connect() as connection:
        if role != "supervisor":
            audit(connection, user, "reveal refused", message_id)
        else:
            row = connection.execute(
                "SELECT m.original_enc, d.reply_enc FROM messages m JOIN drafts d "
                "ON d.message_id=m.id WHERE m.id=?", (message_id,)).fetchone()
            if row is None:
                raise ValueError("No such message")
            audit(connection, user, "real data viewed", message_id)
            return {"original": vault.unlock(row["original_enc"]) or "(deleted)",
                    "reply": vault.unlock(row["reply_enc"]) or "(deleted)"}
    raise PermissionError("Only a supervisor can see real values")


def dashboard():
    with db.connect() as connection:

        def count(sql):
            return connection.execute(sql).fetchone()[0]

        return {
            "total": count("SELECT count(*) FROM messages"),
            "waiting": count("SELECT count(*) FROM messages WHERE status='waiting'"),
            "blocked": count("SELECT count(*) FROM audit_log WHERE event='gate blocked'"),
            "could_be_automatic": count("SELECT count(*) FROM drafts WHERE would_auto=1"),
            "automatic_checked": count(
                "SELECT count(*) FROM drafts JOIN decisions USING(message_id) WHERE would_auto=1"),
            "automatic_agreed": count(
                "SELECT count(*) FROM drafts JOIN decisions USING(message_id) "
                "WHERE would_auto=1 AND decision='approved'"),
            "queue": [dict(row) for row in connection.execute(
                "SELECT id, status, kind, masked FROM messages "
                "WHERE status IN ('waiting','blocked') ORDER BY status, id")],
            "log": [dict(row) for row in connection.execute(
                "SELECT at, who, event, message_id, detail FROM audit_log "
                "ORDER BY id DESC LIMIT 30")],
        }


def purge(days=None):
    """Delete personal text of closed messages after a set time."""
    days = int(os.environ.get("RETAIN_DAYS", 30) if days is None else days)
    if days < 0:
        raise ValueError("Days cannot be negative")
    with db.connect() as connection:
        age = (f"-{days} days",)
        connection.execute(
            "UPDATE drafts SET reply_enc=NULL WHERE message_id IN (SELECT id FROM messages "
            "WHERE status IN ('approved','rejected') AND received <= datetime('now', ?))", age)
        number = connection.execute(
            "UPDATE messages SET original_enc=NULL WHERE original_enc IS NOT NULL "
            "AND status IN ('approved','rejected') AND received <= datetime('now', ?)",
            age).rowcount
        audit(connection, "system", "old data deleted", detail=f"{number} messages")
    return number
