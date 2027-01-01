"""MCP: share the two order tools with other AI apps, such as Claude Code."""
from mcp.server import MCPServer

from order_helper import checks, tools

server = MCPServer("order-helper")


@server.tool()
def get_order(order_id: str) -> dict:
    """Look up an order's item, status, due date and days late."""
    return tools.get_order(order_id)


@server.tool()
def get_late_policy(days_late: int) -> dict:
    """Get what the shop may offer for a late order."""
    return tools.get_late_policy(days_late)


@server.tool()
def check_draft(question: str, draft: str) -> list:
    """Warn about made-up details and other AI limits in a draft reply."""
    return checks.check_draft(question, draft)


if __name__ == "__main__":
    server.run()
