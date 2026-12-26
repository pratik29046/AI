# Tool use

[Claude Platform 101](README.md) · Module 5 of 13

## In simple words

A tool is a function that you let Claude ask for. Claude asks, and your code runs it.

## Key ideas

| Idea | Meaning |
|---|---|
| **Name** | What the tool is called |
| **Description** | When to use it. A vague one leads to wrong calls |
| **Input schema** | What information it needs |
| **Tool result** | What your code sends back |
| **Tool runner** | An SDK helper that can run the loop for you |

## In our project

We have three tools in `order_helper/tools.py`: `get_order`, `get_late_policy` and `load_skill`. We wrote the loop ourselves, so we do not use the tool runner.

![Tools and skills](../../doc/images/03-tools-and-skills.png)

## Example

Weak description: "Gets data." Better: "Look up an order's item, status, due date and days late."

## Try it

1. Add a tool called `get_shop_hours`.
2. Add it to `TOOLS` and `run_tool`, and write a test.
3. Run `python -m unittest`.

## Course lesson

- [What is tool use?](https://academy.claude.com/courses/claude-platform-101/what-is-tool-use)

---

[← The agent loop](04-agent-loop.md) · [Thinking →](06-thinking.md)
