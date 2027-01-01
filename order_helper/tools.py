"""The three tools Claude is allowed to use."""
from .data import TODAY
from .db import Orders
from .skills import load_skill


ORDERS = Orders()  # reads the database


def get_order(order_id: str) -> dict:
    """Look up one order. The customer's email is never given to the AI."""
    order = ORDERS.get(order_id.strip().lstrip("#"))
    if order is None:
        return {"error": f"Order {order_id} was not found"}
    late = 0
    if order["status"] != "Delivered":
        late = max(0, (TODAY - order["due"]).days)
    return {
        "order_id": order_id.strip().lstrip("#"),
        "item": order["item"],
        "status": order["status"],
        "due_date": order["due"].isoformat(),
        "days_late": late,
    }


def get_late_policy(days_late: int) -> dict:
    """Return what the shop offers for a late order."""
    if days_late <= 0:
        return {"offer": "No offer, the order is not late"}
    if days_late < 4:
        return {"offer": "Apology only"}
    return {"offer": "Apology and free delivery on the next order"}


# The list that tells Claude which tools exist and when to use them.
TOOLS = [
    {
        "name": "get_order",
        "description": "Look up an order's item, status, due date and days late.",
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "For example 1002"}
            },
            "required": ["order_id"],
        },
    },
    {
        "name": "get_late_policy",
        "description": "Get what we may offer for a late order. "
                       "Use it whenever days_late is above 0.",
        "input_schema": {
            "type": "object",
            "properties": {"days_late": {"type": "integer"}},
            "required": ["days_late"],
        },
    },
    {
        "name": "load_skill",
        "description": "Load the full steps of a skill before writing a reply.",
        "input_schema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "For example order-reply"}
            },
            "required": ["name"],
        },
    },
]


def run_tool(name: str, tool_input: dict) -> dict:
    """Our code runs the tool. Claude only asks for it."""
    try:
        if name == "get_order":
            return get_order(tool_input["order_id"])
        if name == "get_late_policy":
            return get_late_policy(tool_input["days_late"])
        if name == "load_skill":
            return load_skill(tool_input["name"])
    except (KeyError, TypeError, AttributeError) as error:
        return {"error": f"Bad tool input: {error!r}"}
    except OSError:  # for example, the database cannot be reached
        return {"error": "The order system is not available"}
    return {"error": f"Unknown tool: {name}"}
