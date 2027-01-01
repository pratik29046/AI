# Skills

[Claude Code 101](README.md) · Module 10 of 12

## In simple words

A skill teaches Claude Code how to do one kind of task. You write it once and it is used when it fits.

## Key ideas

| Idea | Meaning |
|---|---|
| `SKILL.md` | The steps |
| **Description** | Claude uses it to decide if the skill fits |
| **Loading** | Only the name and description load first |
| Skill or `CLAUDE.md`? | A skill is for one kind of task. `CLAUDE.md` is for rules that always apply |

## In our project

| Skill | For |
|---|---|
| `add-tool` | Developers: add a new tool safely |
| `add-training-questions` | Developers: teach the offline model |
| `order-reply`, `complaint-reply` | The app, when it uses Claude |

## Example

"Customers keep asking about gift wrapping. Teach the offline model." Claude Code should pick `add-training-questions`.

## Try it

1. Ask for a new tool.
2. Check that it follows the steps in `add-tool`.

## Course lesson

- [Skills](https://academy.claude.com/courses/claude-code-101/skills)

---

[← Subagents](09-subagents.md) · [MCP →](11-mcp.md)
