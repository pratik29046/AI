# Course 2: Claude Platform 101

How to build with Claude. Course: [Claude Platform 101](https://academy.claude.com/courses/claude-platform-101)

[Back to the main guide](../README.md)

## Lessons in this project

| Lesson | Meaning | Where |
|---|---|---|
| API call | Our code sends a request to Claude | `client.messages.create` in `order_helper/agent.py` |
| Model choice | Test models, then balance quality, speed and cost | `compare_models.py` |
| Agent loop | Claude asks, our code acts, repeat until done | `run_agent` in `order_helper/agent.py` |
| Tool use | Claude asks, our code runs the tool | `order_helper/tools.py` |
| Skills | Reusable written steps | `.claude/skills/` |
| MCP | Share tools with other AI apps | `mcp_server.py` and `.mcp.json` |
| Claude Code | AI help while coding | `CLAUDE.md` and `.claude/` |

## Lessons not in this project yet

| Lesson | Meaning |
|---|---|
| Thinking | More reasoning for hard problems |
| Built-in tools | Web search, web fetch and code execution |
| Context management | Keep long chats small and affordable |
| Managed agents | Anthropic runs the agent for you |

## Try it

1. Run `python run.py --demo` and follow case 2 from question to reply.
2. Add an order to `order_helper/data.py` and ask about it.
3. Add a new tool, then run `python -m unittest`.
