"""MCP: share the same two tools with other AI apps, such as Claude Code."""
from mcp.server import MCPServer

import orders

server = MCPServer("order-helper")


@server.tool()
def get_order(order_id: str) -> dict:
    """Look up an order's item, status, due date and days late."""
    return orders.get_order(order_id)


@server.tool()
def get_late_policy(days_late: int) -> dict:
    """Get what the shop may offer for a late order."""
    return orders.get_late_policy(days_late)


if __name__ == "__main__":
    server.run()
