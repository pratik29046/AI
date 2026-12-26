# Context management

[Claude Platform 101](README.md) · Module 10 of 13

## In simple words

Context is everything Claude reads on each turn. It costs money and has a limit, so give it the right things, not everything.

## Key ideas

| Idea | Meaning |
|---|---|
| **Load when needed** | Give a little, and let tools fetch more |
| **Compaction** | Older messages are summarised automatically |
| **Prompt caching** | Reuse text that stays the same, at a lower cost |
| **Memory tool** | Keep notes between sessions |

## In our project

We use the first one: Claude gets one order, not all orders, and loads a skill only when needed. Our chats are short, so we do not need the others yet.

## Example

Do not send a 300-page manual. Give Claude a tool that finds the right section.

## Try it

1. Find where the project loads information only when needed. (Hint: `load_skill`.)

## Course lesson

- [Context management](https://academy.claude.com/courses/claude-platform-101/context-management)

---

[← MCP](09-mcp.md) · [Managed agents →](11-managed-agents.md)
