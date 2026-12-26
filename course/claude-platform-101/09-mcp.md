# MCP

[Claude Platform 101](README.md) · Module 9 of 13

## In simple words

MCP is a standard way to connect Claude to other services, so you do not build each connection yourself.

## Key ideas

| Idea | Meaning |
|---|---|
| **Tools** | Your own systems. You maintain them |
| **Skills** | Your own procedures |
| **MCP** | Usually another company's service. They maintain the server |
| **Limit access** | Allow only the tools you need, such as read-only ones |

## In our project

We did the other side: `mcp_server.py` is our own MCP server, so Claude Code can use our order tools. `.mcp.json` connects it.

![MCP](../../doc/images/04-mcp.png)

## Example

Connect a chat service so Claude can search messages, but not post or delete.

## Try it

1. Open the project in Claude Code and approve `order-helper`.
2. Ask: `Use order-helper to check order 1002`.

## Course lesson

- [MCP](https://academy.claude.com/courses/claude-platform-101/mcp)

---

[← Skills](08-skills.md) · [Context management →](10-context-management.md)
