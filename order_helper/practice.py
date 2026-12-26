"""A stand-in for Claude, so you can rehearse and test without an API key.

It follows a fixed script. It is not AI.
"""
import json
import re
from types import SimpleNamespace as Obj


class PracticeClient:
    def __init__(self):
        self.messages = self  # so client.messages.create(...) works

    def create(self, messages, **_):
        results = {  # tool name -> what our code returned
            item["tool_use_id"].removeprefix("practice_"): json.loads(item["content"])
            for message in messages if isinstance(message["content"], list)
            for item in message["content"]
            if isinstance(item, dict) and item.get("type") == "tool_result"
        }
        if not results:
            number = re.search(r"\d{4}", messages[0]["content"])
            if not number:
                return self._text("Happy to help! Could you share your order number?")
            return self._tool("get_order", {"order_id": number.group()})

        order = results["get_order"]
        if "error" in order:
            return self._text("Sorry, I can't find that order. "
                              "Could you check the number?")
        if order["days_late"] > 0 and "get_late_policy" not in results:
            return self._tool("get_late_policy", {"days_late": order["days_late"]})
        if "load_skill" not in results:
            return self._tool("load_skill", {"name": "order-reply"})
        text = (f"Hello! Your {order['item']} (order {order['order_id']}) "
                f"has this status: {order['status']}.")
        if order["days_late"] > 0:
            text += (f" It is {order['days_late']} days late, and we are sorry. "
                     f"What we can offer: {results['get_late_policy']['offer']}.")
        return self._text(text)

    def _tool(self, name, tool_input):
        block = Obj(type="tool_use", id=f"practice_{name}", name=name, input=tool_input)
        return self._reply("tool_use", block)

    def _text(self, text):
        return self._reply("end_turn", Obj(type="text", text=text))

    def _reply(self, reason, block):
        return Obj(stop_reason=reason, content=[block],
                   usage=Obj(input_tokens=0, output_tokens=0))
