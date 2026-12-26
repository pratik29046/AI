# Order Help Assistant

A small AI agent built with Claude. A customer asks about an order, Claude looks it up and drafts a reply, and a person approves it.

All orders are made up. The project never sends an email.

**Contents:** [Quick start](#1-quick-start) · [How it works](#2-how-it-works) · [Agent](#3-the-agent) · [Tools](#4-the-tools) · [MCP](#5-mcp) · [Models](#6-choosing-a-model) · [Safety](#7-safety) · [Files](#8-files) · [Course ideas](#9-course-ideas-in-this-project) · [Demo](#10-five-minute-demo) · [Tests](#11-tests) · [Problems](#12-common-problems) · [Next steps](#13-not-included-yet)

## 1. Quick start

You need Python 3.10 or newer.

### Practice mode (no key, no cost)

```
python app.py --practice
```

Type `Where is order 1002?`. Practice mode uses scripted replies from `practice.py`. It is not real AI.

### Real Claude

1. Get an API key and add credit at platform.claude.com.
2. Install the libraries: `pip install anthropic "mcp>=2"`
3. Set your key in the same terminal:
   - Mac or Linux: `export ANTHROPIC_API_KEY="your-key"`
   - Windows PowerShell: `$env:ANTHROPIC_API_KEY="your-key"`
4. Run `python app.py`

Never put the key in the code or on GitHub.

## 2. How it works

```mermaid
flowchart TD
    A[Customer question] --> B[app.py sends it to Claude]
    B --> C{Does Claude need a tool?}
    C -- Yes --> D[Our code runs the tool]
    D --> E[Result goes back to Claude]
    E --> C
    C -- No --> F[Claude writes a draft]
    F --> G{Does a person approve it?}
    G -- Yes --> H[Saved to approved_replies.txt]
    G -- No --> I[Nothing is saved]
```

## 3. The agent

A chatbot only answers. An **agent** can take steps: it asks for a tool, reads the result, and decides what to do next.

The agent is the function `run_agent` in `app.py`. It repeats this loop:

1. Send Claude the instructions, the tool list and the conversation.
2. If Claude asks for a tool (`stop_reason` is `tool_use`), run it and send the result back.
3. If Claude has finished (`stop_reason` is `end_turn`), return the draft.
4. Stop with an error after 6 steps (`MAX_STEPS`), so it cannot run forever.

### Example: a late order

| Step | Who | What happens |
|---|---|---|
| 1 | Customer | "Where is order 1002?" |
| 2 | Claude | Asks for `get_order` with `order_id` = 1002 |
| 3 | Our code | Returns: Wireless mouse, Delayed in transit, 5 days late |
| 4 | Claude | Asks for `get_late_policy` with `days_late` = 5 |
| 5 | Our code | Returns: Apology and free delivery on the next order |
| 6 | Claude | Writes the draft reply |
| 7 | Person | Approves or rejects it |

## 4. The tools

The project has two tools, both in `orders.py`. **Claude never runs a tool itself.** It only asks, and our code runs it.

| Tool | Input | What it returns | When Claude should use it |
|---|---|---|---|
| `get_order` | `order_id` (text) | Item, status, due date, days late | The customer gives an order number |
| `get_late_policy` | `days_late` (whole number) | What the shop may offer | The order is late |

If the order does not exist or the input is wrong, the tool returns an `error` message instead.

### Late order policy

| Days late | Offer |
|---|---|
| 0 | No offer |
| 1 to 3 | Apology only |
| 4 or more | Apology and free delivery on the next order |

### Test orders

Dates are counted from today, so the demo always works.

| Order | Item | Status | Late? |
|---|---|---|---|
| 1001 | Laptop stand | Shipped | No, due in 2 days |
| 1002 | Wireless mouse | Delayed in transit | Yes, 5 days |
| 1003 | Keyboard | Delivered | No |

### How to add a tool

1. Write a function in `orders.py`.
2. Describe it in the `TOOLS` list, so Claude knows when to use it.
3. Add it to `run_tool`.
4. Add it to `mcp_server.py` if other apps need it.
5. Add a test in `test_app.py`.

## 5. MCP

**MCP (Model Context Protocol)** is a standard way to connect AI apps to tools. It is a bit like a USB port: build the connection once, and many apps can use it.

`mcp_server.py` shares the same two tools through MCP.

```mermaid
flowchart LR
    A[app.py] -->|calls directly| T[Tools in orders.py]
    B[Claude Code or another MCP app] -->|MCP| M[mcp_server.py]
    M --> T
```

`app.py` does **not** use MCP, because the tools are in the same project. MCP is for *other* apps that need them.

### Connect it to Claude Code

In this folder, run:

```
claude mcp add order-helper -- python mcp_server.py
```

Then open `claude` and ask: `Use order-helper to check order 1002`.

You do not need to start the server yourself. Claude Code starts it.

### Direct tools or MCP?

| | Direct tools (`app.py`) | MCP (`mcp_server.py`) |
|---|---|---|
| Best for | One app | Sharing tools between apps |
| Who runs the loop | Our code | The other app |
| Human approval | Our y/n check | Depends on the other app |

## 6. Choosing a model

`app.py` uses `claude-haiku-5-5`. Change `MODEL` in `app.py` to use another one.

To compare three models on the same questions, run:

```
python compare_models.py
```

It shows correct answers, time and tokens for each model. It needs an API key and uses a little credit. Pick the cheapest model that passes, and read some replies yourself too.

## 7. Safety

| Risk | What the project does |
|---|---|
| Claude invents a date or offer | Instructions say to use only facts from tools, and a person checks the draft |
| A wrong reply reaches a customer | A person must approve, and no email is sent |
| Private data goes to the AI | `get_order` leaves out the customer's email |
| Claude asks for an unknown tool | `run_tool` returns an error |
| The agent never stops | It stops after 6 steps |
| The API key leaks | The key is read from the computer, not from the code |

This is a demo. Before real use it needs a real database, a login, and a check that the customer owns the order.

## 8. Files

| File | What it does |
|---|---|
| `app.py` | The agent, Claude's instructions and the approval step |
| `orders.py` | Made-up orders and the two tools |
| `mcp_server.py` | Shares the tools through MCP |
| `compare_models.py` | Compares three Claude models |
| `practice.py` | Scripted stand-in for Claude |
| `test_app.py` | Automatic tests |

## 9. Course ideas in this project

| Course | Idea | Where |
|---|---|---|
| AI Fluency | Delegation | Claude drafts, a person decides |
| AI Fluency | Description | `INSTRUCTIONS` in `app.py` |
| AI Fluency | Discernment | The y/n check and the tests |
| AI Fluency | Diligence | "Drafted with AI" note, and hidden emails |
| Claude Platform 101 | API call | `client.messages.create` in `app.py` |
| Claude Platform 101 | Agent loop | `run_agent` in `app.py` |
| Claude Platform 101 | Tool use | `orders.py` |
| Claude Platform 101 | Model choice | `compare_models.py` |
| Claude Platform 101 | MCP | `mcp_server.py` |

## 10. Five-minute demo

1. **Late order:** ask `Where is order 1002?`. Point out the two tool calls, then approve.
2. **Missing number:** ask `Where is my order?`. It should ask for the number and not guess.
3. **Unknown order:** ask `Where is order 9999?`. Type `n` to show that a person can reject.
4. **Code:** show `INSTRUCTIONS` and `run_agent`.
5. **Close:** "AI does the first draft. People make the final decision."

If you use practice mode, tell your team that the replies are scripted.

## 11. Tests

```
python -m unittest
```

The 8 tests check the tools and the agent loop. They use practice mode, so they are free, but they do not check the quality of real Claude replies.

## 12. Common problems

| Problem | Fix |
|---|---|
| `python` is not found | Try `python3`, or `py` on Windows |
| `No module named 'anthropic'` | Run `pip install anthropic "mcp>=2"` |
| Sign-in or API key error | Set `ANTHROPIC_API_KEY` again in the same terminal |
| Credit or billing error | Add credit at platform.claude.com |
| MCP import error | Run `pip install --upgrade "mcp>=2"` |

## 13. Not included yet

These course topics are not in the project. They are good next steps:

- **Skills:** save the shop's reply style as a reusable procedure.
- **Built-in tools:** for example, web search for courier delays.
- **Extended thinking:** more reasoning for difficult complaints.
- **Context management:** shorten old messages in long chats.
- **Managed agents:** let Anthropic run the agent for long background jobs.
