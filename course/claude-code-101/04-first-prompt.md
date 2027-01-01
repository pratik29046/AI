# Your first prompt

[Claude Code 101](README.md) · Module 4 of 12

## In simple words

Say exactly what you want, and choose how much it may do alone. Press `Shift + Tab` to change the mode.

## Key ideas

| Idea | Meaning |
|---|---|
| **Manual** | Asks before every edit and command |
| **Auto-accept** | Edits files freely, but asks before most commands |
| **Plan Mode** | Reads and plans, but does not change your files |
| **Auto** | Works with few questions, with a safety check in the background |

## In our project

For this project, start in Plan Mode. Use Manual when you change `app.py`, because it holds the approval step.

## Example

**Weak:** "Add shop hours."

**Better:** "Add a tool that returns our shop hours. Follow the style of `get_late_policy` in `order_helper/tools.py`. Add one normal test and one error test. Run all the tests."

## Try it

1. Turn on Plan Mode.
2. Paste the better prompt.
3. Check that the plan names the right files. Do not approve it yet.

## Course lesson

- [Your first prompt](https://academy.claude.com/courses/claude-code-101/your-first-prompt)

---

[← Installing Claude Code](03-installing.md) · [Explore, plan, code, commit →](05-explore-plan-code-commit.md)
