"""A stand-in for Claude, so you can rehearse and test without an API key.

It follows a fixed script. It is not AI.
"""
import json
import re
from types import SimpleNamespace as Obj

UPSET_WORDS = ("refund", "manager", "angry", "unacceptable")


class PracticeClient:
    def __init__(self):
        self.messages = self  # so client.messages.create(...) works

    def create(self, messages, **_):
        question = messages[0]["content"]
        upset = any(word in question.lower() for word in UPSET_WORDS)
        results = {  # tool call id -> what our code returned
            item["tool_use_id"]: json.loads(item["content"])
            for message in messages if isinstance(message["content"], list)
            for item in message["content"]
            if isinstance(item, dict) and item.get("type") == "tool_result"
        }

        if "order" not in results:
            number = re.search(r"\d{4}", question)
            if not number:
                return self._text("Happy to help! Could you share your order number?")
            return self._tool("order", "get_order", {"order_id": number.group()})

        order = results["order"]
        if "not available" in order.get("error", ""):
            return self._text("Sorry, I can't check your order right now. "
                              "Our team will look into it and reply to you.")
        if "error" in order:
            return self._text("Sorry, I can't find that order. "
                              "Could you check the order number?")
        if order["days_late"] > 0 and "policy" not in results:
            return self._tool("policy", "get_late_policy", {"days_late": order["days_late"]})
        if "skill" not in results:
            return self._tool("skill", "load_skill", {"name": "order-reply"})
        if upset and "skill2" not in results:
            return self._tool("skill2", "load_skill", {"name": "complaint-reply"})
        return self._text(self._write(order, results.get("policy"), upset))

    @staticmethod
    def _write(order, policy, upset):
        name = f"{order['item'].lower()} (order {order['order_id']})"
        if order["status"] == "Delivered":
            return (f"Hello! Your {name} shows as delivered. "
                    "If you do not have it, please reply and we will help.")
        if not policy:
            return (f"Hello! Your {name} has shipped and is due on "
                    f"{order['due_date']}. Reply here if you need anything else.")
        late = f"Your {name} is {order['days_late']} days late, and we are sorry."
        offer = f"We can offer {policy['offer'][0].lower()}{policy['offer'][1:]}."
        offer = offer.replace("apology and ", "")
        if upset:
            return (f"{late} {offer} A team member needs to decide on a refund, "
                    "so we are passing your request to them.")
        return f"Hello! {late} {offer} Reply here if you need anything else."

    def _tool(self, call_id, name, tool_input):
        return self._reply("tool_use", Obj(type="tool_use", id=call_id,
                                           name=name, input=tool_input))

    def _text(self, text):
        return self._reply("end_turn", Obj(type="text", text=text))

    def _reply(self, reason, block):
        return Obj(stop_reason=reason, content=[block],
                   usage=Obj(input_tokens=0, output_tokens=0))
