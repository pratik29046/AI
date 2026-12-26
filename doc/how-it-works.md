# How the project works, in pictures

[Back to the main guide](../README.md)

## 1. The full flow

![Flow from the customer's question to an approved reply](images/01-project-flow.png)

A customer asks a question. The agent uses tools until it has the facts, then writes a draft. The agent can be [our own offline model](offline-agent.md) or Claude. A person approves or rejects it.

## 2. The agent, step by step

![Eleven steps between the customer, our code, Claude and a team member](images/02-agent-steps.png)

This is what happens with Claude for order 1002, which is late. Claude decides the next step each time, so real runs may use a different order of steps.

## 3. Tools and skills

![Claude asks for three tools, and our code returns the results](images/03-tools-and-skills.png)

`load_skill` is also a tool. It gives Claude the written steps for a good reply.

## 4. MCP

![app.py calls the tools directly, and Claude Code reaches them through MCP](images/04-mcp.png)

Our app does not need MCP. It is there so other AI apps can use the same order tools.

## 5. Demo output

Saved output from our offline agent. To make it again, run `python run.py --demo`. It also saves a web page, `doc/demo-output.html`.

### Customer questions

![Five customer questions with every agent step and the draft reply](images/05-demo-customers.png)

### When something goes wrong

![Three errors: wrong order number, order system down, online AI not reachable](images/06-demo-errors.png)

The outages in cases 7 and 8 are created on purpose.
