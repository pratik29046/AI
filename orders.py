"""Made-up shop data, and the two tools Claude is allowed to use."""
from datetime import date, timedelta

TODAY = date.today()

# All of this is fake. "due" is counted from today, so the demo always works.
ORDERS = {
    "1001": {"item": "Laptop stand", "status": "Shipped",
             "due": TODAY + timedelta(days=2), "email": "asha@example.com"},
    "1002": {"item": "Wireless mouse", "status": "Delayed in transit",
             "due": TODAY - timedelta(days=5), "email": "ravi@example.com"},
    "1003": {"item": "Keyboard", "status": "Delivered",
             "due": TODAY - timedelta(days=1), "email": "meera@example.com"},
}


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
]


def run_tool(name: str, tool_input: dict) -> dict:
    """Our code runs the tool. Claude only asks for it."""
    try:
        if name == "get_order":
            return get_order(tool_input["order_id"])
        if name == "get_late_policy":
            return get_late_policy(tool_input["days_late"])
    except (KeyError, TypeError, AttributeError) as error:
        return {"error": f"Bad tool input: {error!r}"}
    return {"error": f"Unknown tool: {name}"}
