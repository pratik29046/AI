# The agent loop

[Claude Platform 101](README.md) · Module 4 of 13

## In simple words

An agent is Claude in a loop: look, decide, act, repeat.

## Key ideas

| Idea | Meaning |
|---|---|
| `tool_use` | Claude wants a tool. Run it and continue |
| `end_turn` | Claude has finished. Stop |
| **Anything else** | For example, the reply was cut off. Stop, or you may pay for the same request again |

## In our project

`run_agent` in `order_helper/agent.py` handles all three. It also stops after 8 steps.

![Agent steps](../../doc/images/02-agent-steps.png)

## Example

Order 1002: find the order, check the late policy, load the skill, write the reply.

## Try it

1. Run `python run.py --demo`.
2. Count the tool calls in case 4.

## Course lesson

- [The agent loop explained](https://academy.claude.com/courses/claude-platform-101/the-agent-loop-explained)

---

[← Choosing the right model](03-choosing-a-model.md) · [Tool use →](05-tool-use.md)
