# Subagents

[Claude Code 101](README.md) · Module 9 of 12

## In simple words

A subagent does one job with its own memory and returns a short answer. Your main chat stays clean.

## Key ideas

| Idea | Meaning |
|---|---|
| **Where** | `.claude/agents/` for this project |
| **Description** | Tells Claude when to use it |
| **Good for** | Searching, research, reviews |
| **Tools** | You can limit what it may use |

## In our project

| Subagent | Job |
|---|---|
| `code-reviewer` | Checks code changes against our rules |
| `docs-checker` | Checks that the guides match the code |

Both can only read. They cannot change files.

## Example

"Use the docs-checker agent to check the README."

## Try it

1. Run the example.
2. Compare its answer with the real files.
3. If a new subagent does not appear, restart Claude Code.

## Course lesson

- [Subagents](https://academy.claude.com/courses/claude-code-101/subagents)

---

[← The CLAUDE.md file](08-claude-md.md) · [Skills →](10-skills.md)
