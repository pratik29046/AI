# How Claude Code works

[Claude Code 101](README.md) · Module 2 of 12

## In simple words

It repeats three steps: collect information, act, and check the result. You can stop or guide it at any time.

## Key ideas

| Idea | Meaning |
|---|---|
| **Agentic loop** | Collect, act, check, repeat |
| **Context window** | What it can hold at one time |
| **Tools** | How it reads files, edits and runs commands |
| **Permissions** | What it may do without asking |

## In our project

`.claude/settings.json` lets it run the tests and the demo without asking. It may not read `.env` files.

## Example

You ask for a bug fix. It reads the code, changes it, runs the tests, sees a failure, and tries again.

## Try it

1. Open `.claude/settings.json`.
2. Find one thing that is allowed and one that is denied.

## Course lesson

- [How Claude Code works](https://academy.claude.com/courses/claude-code-101/how-claude-code-works)

---

[← What is Claude Code?](01-what-is-claude-code.md) · [Installing Claude Code →](03-installing.md)
