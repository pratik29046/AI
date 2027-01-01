# Context management

[Claude Code 101](README.md) · Module 6 of 12

## In simple words

Everything in the chat uses memory: messages, files and results. Keep only what helps.

## Key ideas

| Idea | Meaning |
|---|---|
| `/context` | Shows what uses the memory |
| `/compact` | Shortens the chat. Use it to continue the same task |
| `/clear` | Starts fresh. Use it for a new task |
| `CLAUDE.md` | For things to remember every time |
| **Subagents** | Do the reading somewhere else and return a summary |

## In our project

`model.json` is large and not useful to read. Ask about `model.py` or `train.py` instead.

## Example

You finished shop hours and now want to fix a picture. Use `/clear` first.

## Try it

1. Run `/context` before and after reading a few files.
2. Run `/clear` and run it again.

## Course lesson

- [Context management](https://academy.claude.com/courses/claude-code-101/context-management)

---

[← Explore, plan, code, commit](05-explore-plan-code-commit.md) · [Code review →](07-code-review.md)
