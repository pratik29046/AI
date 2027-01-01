# Course modules

One page for each module, with simple words, key ideas, where it is in our project, and something to try.

| Course | What you learn | Modules |
|---|---|---|
| [AI Fluency](ai-fluency/README.md) | How to work well with AI | 9 |
| [Claude Platform 101](claude-platform-101/README.md) | How to build with Claude | 13 |
| [Claude Code 101](claude-code-101/README.md) | How to use Claude Code on your code | 12 |
| [AI capabilities and limitations](ai-capabilities-and-limitations/README.md) | Why AI gets things right or wrong | 13 |

**New to this?** Start with [Delegation](ai-fluency/04-delegation.md), then [The agent loop](claude-platform-101/04-agent-loop.md), then [Explore, plan, code, commit](claude-code-101/05-explore-plan-code-commit.md).

## What each course added to this project

| Course | What we learned | What we built | Where |
|---|---|---|---|
| AI Fluency | Delegation | The agent drafts, a person decides | `app.py` |
| AI Fluency | Description | Clear instructions for Claude | `order_helper/agent.py` |
| AI Fluency | Discernment | Approval step, 31 tests and 12 browser tests | `app.py`, `tests/` |
| AI Fluency | Diligence | Hidden emails and a "Drafted with AI" note | `order_helper/tools.py`, `app.py` |
| Claude Platform 101 | API and agent loop | The loop that asks, acts and repeats | `order_helper/agent.py` |
| Claude Platform 101 | Tool use | 3 tools | `order_helper/tools.py` |
| Claude Platform 101 | Model choice | A script that compares 3 models | `compare_models.py` |
| Claude Platform 101 | Skills | 2 reply skills | `.claude/skills/` |
| Claude Platform 101 | MCP | Our own MCP server | `mcp_server.py` |
| Claude Code 101 | `CLAUDE.md` | Project rules and workflow | `CLAUDE.md` |
| Claude Code 101 | Permissions and hooks | A guard, and tests after each edit | `.claude/settings.json`, `.claude/hooks/` |
| Claude Code 101 | Subagents | Code reviewer and docs checker | `.claude/agents/` |
| Claude Code 101 | Skills | 2 developer skills | `.claude/skills/` |
| Claude Code 101 | Plan, code, review, commit | A guide with a full example | `doc/claude-code-guide.md` |
| AI capabilities and limitations | Next token prediction | Warns about made-up details | `order_helper/checks.py` |
| AI capabilities and limitations | Knowledge | Warns when no tool knows the answer | `order_helper/checks.py` |
| AI capabilities and limitations | Working memory | Warns about long or crowded messages | `order_helper/checks.py` |
| AI capabilities and limitations | Steerability | Warns about hidden instructions | `order_helper/checks.py` |
| AI capabilities and limitations | Checking often | Automatic check, on every change and each Monday | `check_limits.py`, `.github/workflows/tests.yml` |

**Our own additions:** [an offline agent](../doc/offline-agent.md) that works without Claude, and [a web page with Playwright tests](../doc/playwright.md).

**Not built yet:** thinking, built-in tools and managed agents. Their pages explain them.

## Badges

| AI Fluency | Claude Platform 101 | Claude Code 101 | AI limits |
|:---:|:---:|:---:|:---:|
| [![AI Fluency: Framework and foundations completion badge, presented to Pratik Vitthal Pawade](badges/ai-fluency.png)](https://academy.claude.com/verify/783817308d8d0ff0d874a80744459c97) | [![Claude Platform 101 completion badge, presented to Pratik Vitthal Pawade](badges/claude-platform-101.png)](https://academy.claude.com/verify/5487fdc9f14f7a50185d677a1e9a9f81) | [![Claude Code 101 completion badge, presented to Pratik Vitthal Pawade](badges/claude-code-101.png)](https://academy.claude.com/verify/523aef3edd6a83331374f52cd513f35f) | [![AI capabilities and limitations completion badge, presented to Pratik Vitthal Pawade](badges/ai-capabilities-and-limitations.png)](https://academy.claude.com/verify/ee291159c1dc81d54382b144b1c19345) |
| 23 December 2026 · [Verify](https://academy.claude.com/verify/783817308d8d0ff0d874a80744459c97) | 23 December 2026 · [Verify](https://academy.claude.com/verify/5487fdc9f14f7a50185d677a1e9a9f81) | 1 January 2027 · [Verify](https://academy.claude.com/verify/523aef3edd6a83331374f52cd513f35f) | 1 January 2027 · [Verify](https://academy.claude.com/verify/ee291159c1dc81d54382b144b1c19345) |

[Back to the main guide](../README.md)
