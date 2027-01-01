# MCP

[Claude Code 101](README.md) · Module 11 of 12

## In simple words

MCP connects Claude Code to other tools and data, such as a task list, a database or documents.

## Key ideas

| Idea | Meaning |
|---|---|
| `claude mcp add` | Adds a server |
| `/mcp` | Shows servers, and lets you turn them off |
| `.mcp.json` | Shares a server with the team |
| **Cost** | Each server uses some memory, so turn off what you do not need |

## In our project

`.mcp.json` connects our own server, `mcp_server.py`. First run `pip install -r requirements.txt`.

## Example

"Use order-helper to check order 1002."

## Try it

1. Run `/mcp` and check that `order-helper` is connected.
2. Ask the example question.

## Course lesson

- [MCP](https://academy.claude.com/courses/claude-code-101/mcp)

---

[← Skills](10-skills.md) · [Hooks →](12-hooks.md)
