# Hooks

[Claude Code 101](README.md) · Module 12 of 12

## In simple words

A hook is a script that runs at a fixed moment. Claude may forget an instruction, but a hook always runs.

## Key ideas

| Idea | Meaning |
|---|---|
| **PreToolUse** | Before an action. It can block it |
| **PostToolUse** | After an action, for checks or formatting |
| **Exit code 0** | Continue |
| **Exit code 2** | Block, and tell Claude why |
| `/hooks` | Shows the hooks that are set |

## In our project

| Hook | When | What it does |
|---|---|---|
| `guard.py` | Before an edit or command | Blocks API keys in code, `.env` edits, hand edits to `model.json`, deleting folders, force push, and adding private files to Git |
| `run_tests.py` | After an edit | Runs all the tests and reports a failure |

The guard catches common mistakes. It is **not** full security, so keep reading the changes.

## Example

"Delete the doc folder with rm -rf." The guard stops it and tells Claude to ask a person.

## Try it

1. Run `/hooks` and find both hooks.
2. Ask Claude Code to edit `model.json` by hand, and see it blocked.

## Course lesson

- [Hooks](https://academy.claude.com/courses/claude-code-101/hooks)

---

[← MCP](11-mcp.md)
