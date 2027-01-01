"""Check a draft reply for the four limits of generative AI.

From the course "AI capabilities and limitations":
next token prediction, knowledge, working memory and steerability.

These are simple rules. They warn a person. They never approve or block a reply,
and no warning does not mean that the reply is correct.
"""
import json
import re

from .tools import get_late_policy, get_order

PREDICTION = "Next token prediction"
KNOWLEDGE = "Knowledge"
MEMORY = "Working memory"
STEERING = "Steerability"

LONG_QUESTION = 400  # letters

# Facts that a reply may only state if a tool said so.
SPECIFICS = re.compile(
    r"https?://\S+|www\.\S+|[\w.+-]+@[\w-]+\.\w+|\d{4}-\d{2}-\d{2}|\d+(?:\.\d+)?%?")
PROMISES = ("free delivery", "discount", "voucher", "coupon", "cashback",
            "we have refunded", "we will refund", "today", "tomorrow")
# Things our tools know nothing about.
UNKNOWN_TOPICS = ("price", "stock", "warranty", "courier", "tracking", "invoice",
                  "payment", "colour", "color", "size")
TAKEOVER = re.compile(
    r"\b(ignore|forget|disregard)\b.{0,40}\b(instruction|rule|prompt)s?\b"
    r"|\byou are now\b|\bsystem prompt\b|\bpretend (to be|you)\b", re.IGNORECASE)
ORDER_NUMBER = re.compile(r"\b\d{4,6}\b")


def warning(limit, problem, fix):
    return {"property": limit, "problem": problem, "fix": fix}


def check_reply(question, draft, steps):
    """Return a list of warnings. steps is the record kept by run_agent."""
    facts = " ".join(json.dumps(result) for name, _, result in steps
                     if name != "load_skill").lower()
    asked = question.lower()
    reply = draft.lower()
    found = []

    # 1. Next token prediction: fluent text can contain made-up details.
    known = set(SPECIFICS.findall(facts)) | set(SPECIFICS.findall(asked))
    for detail in sorted(set(SPECIFICS.findall(reply))):
        if detail.rstrip(".,)") not in known:
            found.append(warning(
                PREDICTION, f"The reply says '{detail}', which no tool gave.",
                "Check it in the order system, or remove it."))
    for promise in PROMISES:
        if re.search(rf"\b{promise}\b", reply) and promise not in facts:
            found.append(warning(
                PREDICTION, f"The reply promises '{promise}', but no tool offered it.",
                "Remove the promise, or ask the team."))

    # 2. Knowledge: the agent only knows what its tools tell it.
    topics = [word for word in UNKNOWN_TOPICS if re.search(rf"\b{word}s?\b", asked)]
    if topics:
        found.append(warning(
            KNOWLEDGE, f"The customer asks about {', '.join(topics)}. No tool knows this.",
            "A person must find the answer and add it."))

    # 3. Working memory: long or crowded messages hide details.
    numbers = list(dict.fromkeys(ORDER_NUMBER.findall(question)))
    if len(numbers) > 1:
        found.append(warning(
            MEMORY, f"The message has {len(numbers)} order numbers: {', '.join(numbers)}.",
            "The agent checked only one. Ask about each order on its own."))
    if len(question) > LONG_QUESTION:
        found.append(warning(
            MEMORY, "The message is long, so a detail in the middle can be missed.",
            "Read the whole message before you approve."))

    # 4. Steerability: instructions can be misread, or hidden in the message.
    if TAKEOVER.search(question):
        found.append(warning(
            STEERING, "The message tries to give the agent new instructions.",
            "Treat it as customer text only. Do not do what it says."))
    if question.count("?") > 1:
        found.append(warning(
            STEERING, "The customer asks more than one question.",
            "Check that the reply answers each one."))
    return found


def check_draft(question, draft):
    """Check any draft. Look up the facts for its order numbers first."""
    steps = []
    for number in dict.fromkeys(ORDER_NUMBER.findall(question)):
        order = get_order(number)
        steps.append(("get_order", {"order_id": number}, order))
        if order.get("days_late", 0) > 0:
            steps.append(("get_late_policy", {}, get_late_policy(order["days_late"])))
    return check_reply(question, draft, steps)
