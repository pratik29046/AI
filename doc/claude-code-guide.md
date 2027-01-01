# Claude Code guide

[Back to the main guide](../README.md) · [Course notes](../course/claude-code-101/README.md)

How our team uses Claude Code to change this project.

**Claude Code is only for developing.** The order assistant itself still runs offline, without Claude.

![Explore, plan, code, commit](images/08-claude-code-workflow.png)

## 1. Set up (once)

1. Install Claude Code:
   - Windows PowerShell: `irm https://claude.ai/install.ps1 | iex`
   - Mac, Linux, WSL: `curl -fsSL https://claude.ai/install.sh | bash`
2. Get the project and start it:

```
git clone https://github.com/pratik29046/AI.git
cd AI
pip install -r requirements.txt
claude
```

3. Sign in. You need a paid Claude plan, a Console account, or a supported cloud provider.
4. Read what the project settings do before you approve them. Then run `/hooks` and `/mcp` to check that everything is connected.

**Mac or Linux:** the settings use the command `python`. If you only have `python3`, the hooks and MCP will not start. Test with `python --version`. If it fails, change `python` to `python3` in `.claude/settings.json` and `.mcp.json`.

## 2. What is already set up

| Part | File | What it does |
|---|---|---|
| Project rules | `CLAUDE.md` | Read at the start of every session |
| Permissions | `.claude/settings.json` | Tests and demo run without asking. `.env` cannot be read |
| Hook: guard | `.claude/hooks/guard.py` | Blocks keys in code, risky commands and private files |
| Hook: tests | `.claude/hooks/run_tests.py` | Runs the tests after every code edit |
| Skill | `add-tool` | Steps to add a tool |
| Skill | `add-training-questions` | Steps to teach the offline model |
| Subagent | `code-reviewer` | Reviews code changes, cannot edit |
| Subagent | `docs-checker` | Checks that guides match the code, cannot edit |
| MCP | `.mcp.json` | Connects our order tools |

## 3. Full example: add shop hours in one session

Copy these prompts one at a time.

**Explore and plan.** Press `Shift + Tab` until you see plan mode, then:

> Customers ask when our shop is open. I want a new tool that returns our opening hours, and the offline agent should use it. Read the code, then give me a plan. List every file you will change, and the tests you will add.

Check the plan. Does it include `tools.py`, `client.py`, `replies.json`, the training questions and the tests? If something is missing, say so now.

**Code.** Approve the plan, then:

> Build it. Run all the tests and the 8-case demo at the end, and show me the output.

The test hook runs after each code edit. A failure in the middle is normal, because Claude Code may still need to change the next file.

**Check it yourself.**

1. Run `python app.py` and ask `When are you open?`
2. Read the changes with `/diff`.

**Review.**

> Use the code-reviewer agent to check my changes. Then use the docs-checker agent.

Fix the real problems. Ask for proof: "Run the tests again and show the output."

**Commit.**

> Create a branch called shop-hours, commit this with a short message, and push it.

Then open a pull request. GitHub runs the tests on Windows and Linux. Merge when they pass.

**Before the next task:** `/clear`

## 4. Commands to remember

| Command | Use it to |
|---|---|
| `Shift + Tab` | Change the mode: manual, auto-accept, plan, auto |
| `/diff` | See what changed |
| `/code-review` | Get a fresh review |
| `/rewind` | Go back to before a prompt |
| `/context` | See what fills the memory |
| `/compact` | Shorten the chat and continue the same task |
| `/clear` | Start a new task |
| `/hooks`, `/mcp` | Check hooks and connections |

## 5. Good tasks for one session

| Task | Start with |
|---|---|
| Understand the code | "Explain `order_helper/offline/client.py` to a new developer." |
| Fix a bug | "Order 1002 shows the wrong offer. Write a test that fails, then fix it." |
| Teach the model | "Here are 10 new questions. Add them as training questions." |
| Add a tool | "Add a tool that...", in Plan Mode |
| Update the guides | "Use the docs-checker agent, then fix what it finds." |

## 6. Safety

- **Read every change.** Claude Code can make mistakes.
- **The guard is a safety net, not full security.** It catches common patterns only.
- **Claude Code sends code to Claude.** Do not put real customer data or secrets in this folder.
- **A person still approves every customer reply.** Do not accept a change that removes that step.
