# Building with Claude Code

[Claude Platform 101](README.md) · Module 13 of 13

## In simple words

Claude Code can write the integration for you. You prepare the task and review the result.

## Key ideas

| Idea | Meaning |
|---|---|
| **Good prompt** | Name the file, the pattern to use, and the result you want |
| `/claude-api` | A built-in skill for the Claude API |
| **Your job** | Read the changes before you keep them |

## In our project

`CLAUDE.md` gives Claude Code our rules. `.claude/agents/code-reviewer.md` is a helper that reviews changes. Learn more in [Claude Code 101](../claude-code-101/README.md).

## Example

"In `order_helper/tools.py`, add a tool that returns the shop's hours. Follow the style of `get_late_policy`. Add a test, and run all the tests."

## Try it

1. Try the example prompt in Claude Code.
2. Review the changes and run `python -m unittest`.

## Course lesson

- [Building with Claude Code](https://academy.claude.com/courses/claude-platform-101/building-with-claude-code)

---

[← Building your first managed agent](12-first-managed-agent.md)
