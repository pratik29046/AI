# Code review

[Claude Code 101](README.md) · Module 7 of 12

## In simple words

Do not trust the summary alone. Read the changes, then get a second opinion from a reviewer with a fresh view.

## Key ideas

| Idea | Meaning |
|---|---|
| `/diff` | Shows what changed |
| `/code-review` | Starts a review with a clean memory |
| `/rewind` | Goes back to before a prompt. It does not undo changes made by shell commands |
| **Sort the findings** | Fix now, ask why, or leave for later |

## In our project

We have our own reviewer, `.claude/agents/code-reviewer.md`. It knows our rules, such as "a person approves every reply".

## Example

Look for: changes you did not ask for, removed or weaker tests, new libraries, and keys in the code.

## Try it

1. Make a small change with Claude Code.
2. Read it with `/diff`.
3. Ask: "Use the code-reviewer agent to check my changes."

## Course lesson

- [Code review](https://academy.claude.com/courses/claude-code-101/code-review)

---

[← Context management](06-context-management.md) · [The CLAUDE.md file →](08-claude-md.md)
