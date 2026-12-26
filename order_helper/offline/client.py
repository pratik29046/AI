"""The offline agent. It takes Claude's place in the same agent loop.

The model decides what the question is about. Clear rules choose the next tool.
Replies are built from replies.json, so it can never invent a fact.
"""
import json
import re
from pathlib import Path
from types import SimpleNamespace as Obj

from .model import classify

REPLIES = json.loads((Path(__file__).resolve().parent / "replies.json")
                     .read_text(encoding="utf-8"))
SURE_ENOUGH = 0.5  # below this, a person reads the question


class OfflineClient:
    def __init__(self):
        self.messages = self  # so client.messages.create(...) works, as with Claude

    def create(self, messages, **_):
        question = messages[0]["content"]
        kind, sure = classify(question)
        if sure < SURE_ENOUGH:
            kind = "other"
        results = {  # tool name -> what our code returned
            item["tool_use_id"]: json.loads(item["content"])
            for message in messages if isinstance(message["content"], list)
            for item in message["content"]
            if isinstance(item, dict) and item.get("type") == "tool_result"
        }

        if "get_order" not in results:
            number = re.search(r"\b\d{4,6}\b", question)
            if number:
                return self._tool("get_order", {"order_id": number.group()})
            return self._text(REPLIES["person" if kind == "other" else "ask_number"])

        order = results["get_order"]
        if "error" in order:
            down = "not available" in order["error"]
            return self._text(REPLIES["system_down" if down else "not_found"])
        if order["days_late"] > 0 and "get_late_policy" not in results:
            return self._tool("get_late_policy", {"days_late": order["days_late"]})
        return self._text(write_reply(kind, order, results.get("get_late_policy")))

    def _tool(self, name, tool_input):
        return self._reply("tool_use", Obj(type="tool_use", id=name, name=name,
                                           input=tool_input))

    def _text(self, text):
        return self._reply("end_turn", Obj(type="text", text=text))

    def _reply(self, reason, block):
        return Obj(stop_reason=reason, content=[block],
                   usage=Obj(input_tokens=0, output_tokens=0))


def write_reply(kind, order, policy):
    """Join ready sentences and fill in the facts from the tools."""
    days = order["days_late"]
    facts = {**order, "item": order["item"].lower(),
             "late": f"{days} day{'' if days == 1 else 's'} late"}
    parts = []
    if kind in ("order", "other"):
        parts.append("greeting")
    if order["status"] == "Delivered":
        parts.append({"order": "delivered", "not_received": "delivered_missing"}
                     .get(kind, "delivered_fact"))
    elif days > 0:
        parts.append("late")
        extra = policy["offer"].lower().partition("apology and ")[2]
        if extra:
            facts["offer"] = extra
            parts.append("offer")
    else:
        parts.append("on_time")
    if kind == "order":
        parts.append("closing" if order["status"] != "Delivered" else "")
    elif kind == "other":
        parts.append("complaint")  # not sure, so a person reads it too
    elif parts[-1] != "delivered_missing":
        parts.append(kind)
    return " ".join(REPLIES[part].format(**facts) for part in parts if part)
