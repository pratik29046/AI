# Order Help Assistant

A small AI agent built with Claude. A customer asks about an order, Claude looks it up and drafts a reply, and a person approves it.

All orders are made up. The project never sends an email.

**Contents:** [Quick start](#1-quick-start) · [How it works](#2-how-it-works) · [Agent](#3-the-agent) · [Tools](#4-the-tools) · [Skills](#5-skills) · [MCP](#6-mcp) · [Models](#7-choosing-a-model) · [Safety](#8-safety) · [Folders](#9-folder-structure) · [Course ideas](#10-course-ideas-in-this-project) · [Demo](#11-five-minute-demo) · [Tests](#12-tests) · [Problems](#13-common-problems) · [Next steps](#14-not-included-yet)

## Branches

| Branch | What it is for |
|---|---|
| [`main`](https://github.com/pratik29046/AI/tree/main) | The full project. Make code changes here. |
| [`ai-fluency`](https://github.com/pratik29046/AI/tree/ai-fluency) | The project, plus notes for the AI Fluency course |
| [`claude-platform-101`](https://github.com/pratik29046/AI/tree/claude-platform-101) | The project, plus notes for the Claude Platform 101 course |

The notes are in the `course/` folder of each course branch. When `main` changes, merge it into the course branches:

```
git switch ai-fluency
git merge main
git push
```

Then do the same for `claude-platform-101`.

## 1. Quick start

You need Python 3.10 or newer.

### Auto run (easiest)

- **Windows:** double-click `run.bat`
- **Mac or Linux:** run `python3 run.py`

A menu opens. Choose **1** and 8 customer cases play without typing, including 3 with errors. The output opens as a web page. It is free and uses scripted replies.

Choose **3** to run the same 8 cases with real Claude. This needs an API key.

To start the demo directly, without the menu: `python run.py --demo`

### Practice mode (no key, no cost)

```
python app.py --practice
```

Type `Where is order 1002?`. Practice mode uses scripted replies from `order_helper/practice.py`. It is not real AI.

### Real Claude

1. Get an API key and add credit at platform.claude.com.
2. Install the libraries: `pip install -r requirements.txt`
3. Set your key in the same terminal:
   - Mac or Linux: `export ANTHROPIC_API_KEY="your-key"`
   - Windows PowerShell: `$env:ANTHROPIC_API_KEY="your-key"`
4. Run `python app.py`

Never put the key in the code or on GitHub.

## 2. How it works

![Flow from the customer's question to an approved reply](doc/images/01-project-flow.png)

See all the pictures in [doc/how-it-works.md](doc/how-it-works.md).

## 3. The agent

A chatbot only answers. An **agent** can take steps: it asks for a tool, reads the result, and decides what to do next.

The agent is the function `run_agent` in `order_helper/agent.py`. It repeats this loop:

1. Send Claude the instructions, the tool list and the conversation.
2. If Claude asks for a tool (`stop_reason` is `tool_use`), run it and send the result back.
3. If Claude has finished (`stop_reason` is `end_turn`), return the draft.
4. Stop with an error after 8 steps (`MAX_STEPS`), so it cannot run forever.

### Example: a late order

![The agent steps for a late order](doc/images/02-agent-steps.png)

| Step | Who | What happens |
|---|---|---|
| 1 | Customer | "Where is order 1002?" |
| 2 | Claude | Asks for `get_order` with `order_id` = 1002 |
| 3 | Our code | Returns: Wireless mouse, Delayed in transit, 5 days late |
| 4 | Claude | Asks for `get_late_policy` with `days_late` = 5 |
| 5 | Our code | Returns: Apology and free delivery on the next order |
| 6 | Claude | Asks for the `order-reply` skill |
| 7 | Our code | Returns the steps for writing the reply |
| 8 | Claude | Writes the draft reply |
| 9 | Person | Approves or rejects it |

## 4. The tools

The project has three tools, all listed in `order_helper/tools.py`. **Claude never runs a tool itself.** It only asks, and our code runs it.

| Tool | Input | What it returns | When Claude should use it |
|---|---|---|---|
| `get_order` | `order_id` (text) | Item, status, due date, days late | The customer gives an order number |
| `get_late_policy` | `days_late` (whole number) | What the shop may offer | The order is late |
| `load_skill` | `name` (text) | The full steps of a skill | Before it writes the reply |

![Claude asks for three tools and gets results back](doc/images/03-tools-and-skills.png)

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

1. Write a function in `order_helper/tools.py`.
2. Describe it in the `TOOLS` list, so Claude knows when to use it.
3. Add it to `run_tool`.
4. Add it to `mcp_server.py` if other apps need it.
5. Add a test in `tests/test_app.py`.

## 5. Skills

A **skill** is a written procedure that Claude can reuse. A tool lets Claude *do* something. A skill tells Claude *how* to do it well.

Each skill is a folder with a `SKILL.md` file. It has a name, a description and the steps.

| Skill | What it teaches | When Claude should load it |
|---|---|---|
| `order-reply` | How to write a reply about an order | Every order question |
| `complaint-reply` | How to answer an upset customer | The message is angry, or asks for a refund or manager |

### How it works

1. At the start, Claude sees only each skill's name and description.
2. When a skill fits, Claude asks for it with `load_skill`.
3. Our code sends the full steps, and Claude follows them.

This saves tokens, because long steps are sent only when they are needed.

Here, our own code in `order_helper/skills.py` loads the skills. The Claude Platform also has a built-in Skills feature, which this project does not use.

### Change or add a skill

- **Change one:** edit its `SKILL.md`. You do not need to change any code.
- **Add one:** create `.claude/skills/your-skill/SKILL.md` with a name and description at the top. The app finds it by itself. Then add its name to the test in `tests/test_app.py`.
- **Claude Code** finds the same skills by itself, because they are in `.claude/skills/`.

## 6. MCP

**MCP (Model Context Protocol)** is a standard way to connect AI apps to tools. It is a bit like a USB port: build the connection once, and many apps can use it.

`mcp_server.py` shares `get_order` and `get_late_policy` through MCP. It does not share the skills.

![Two ways to reach the tools](doc/images/04-mcp.png)

`app.py` does **not** use MCP, because the tools are in the same project. MCP is for *other* apps that need them.

### Connect it to Claude Code

The connection is already set up in `.mcp.json`. Open `claude` in this folder and approve `order-helper` when it asks. On Mac or Linux, you may need to change `python` to `python3` in that file.

Then ask: `Use order-helper to check order 1002`.

You do not need to start the server yourself. Claude Code starts it.

### Direct tools or MCP?

| | Direct tools (`app.py`) | MCP (`mcp_server.py`) |
|---|---|---|
| Best for | One app | Sharing tools between apps |
| Who runs the loop | Our code | The other app |
| Human approval | Our y/n check | Depends on the other app |

## 7. Choosing a model

The agent uses `claude-haiku-5-5`. Change `MODEL` in `order_helper/agent.py` to use another one.

To compare three models on the same questions, run:

```
python compare_models.py
```

It shows correct answers, time and tokens for each model. It needs an API key and uses a little credit. Pick the cheapest model that passes, and read some replies yourself too.

## 8. Safety

| Risk | What the project does |
|---|---|
| Claude invents a date or offer | Instructions say to use only facts from tools, and a person checks the draft |
| A wrong reply reaches a customer | A person must approve, and no email is sent |
| Private data goes to the AI | `get_order` leaves out the customer's email |
| Claude asks for an unknown tool | `run_tool` returns an error |
| The order system is down | The tool returns an error, and Claude is told not to guess |
| Claude cannot be reached | The app shows the error and says a person should answer |
| The agent never stops | It stops after 8 steps |
| The API key leaks | The key is read from the computer, not from the code |

This is a demo. Before real use it needs a real database, a login, and a check that the customer owns the order.

## 9. Folder structure

```
AI/
├── .claude/                Settings for Claude Code
│   ├── settings.json       What Claude Code may run or read
│   ├── agents/
│   │   └── code-reviewer.md    A helper that reviews code
│   └── skills/             Reply steps, also used by the app
│       ├── order-reply/
│       │   └── SKILL.md
│       └── complaint-reply/
│           └── SKILL.md
│
├── .mcp.json               Connects Claude Code to our tools
├── .gitignore              Files Git must not save
├── CLAUDE.md               Project rules for Claude Code
├── run.bat                 Start here on Windows: double-click it
├── run.py                  Menu with the auto demo
├── app.py                  The app: asks the question, shows the draft, y/n check
├── compare_models.py       Compares three Claude models
├── mcp_server.py           Shares the tools through MCP
├── requirements.txt        Libraries to install
├── README.md               This guide
│
├── order_helper/           The main code
│   ├── __init__.py         Marks the folder as a Python package
│   ├── agent.py            Claude's instructions and the agent loop
│   ├── tools.py            The tools and the tool list
│   ├── skills.py           Finds and loads the skills
│   ├── data.py             Made-up orders
│   ├── demo.py             The 8 demo cases and the output page
│   └── practice.py         Scripted stand-in for Claude
│
├── doc/
│   ├── how-it-works.md     The project in pictures
│   ├── demo-output.html    Saved output of the demo
│   └── images/             Flow and output pictures
│
└── tests/
    ├── __init__.py         Marks the folder as a Python package
    └── test_app.py         14 automatic tests
```

**Simple rule:** files you run are at the top. Code they use is in `order_helper/`. Everything for Claude Code is in `.claude/`, `CLAUDE.md` and `.mcp.json`. Run every command from the top folder.

Running `app.py` and approving a reply also creates `approved_replies.txt`. `.gitignore` keeps it out of Git.

## 10. Course ideas in this project

| Course | Idea | Where |
|---|---|---|
| AI Fluency | Delegation | Claude drafts, a person decides |
| AI Fluency | Description | `INSTRUCTIONS` in `order_helper/agent.py` |
| AI Fluency | Discernment | The y/n check in `app.py`, and the tests |
| AI Fluency | Diligence | "Drafted with AI" note, and hidden emails |
| Claude Platform 101 | API call | `client.messages.create` in `order_helper/agent.py` |
| Claude Platform 101 | Agent loop | `run_agent` in `order_helper/agent.py` |
| Claude Platform 101 | Tool use | `order_helper/tools.py` |
| Claude Platform 101 | Skills | `.claude/skills/` and `order_helper/skills.py` |
| Claude Platform 101 | Model choice | `compare_models.py` |
| Claude Platform 101 | MCP | `mcp_server.py` and `.mcp.json` |
| Claude Platform 101 | Claude Code | `CLAUDE.md` and `.claude/` |

## 11. Five-minute demo

Short on time? Use the auto demo: `python run.py --demo`. To show it yourself:

1. **Late order:** ask `Where is order 1002?`. Point out the three tool calls, including the skill, then approve.
2. **Missing number:** ask `Where is my order?`. It should ask for the number and not guess.
3. **Unknown order:** ask `Where is order 9999?`. Type `n` to show that a person can reject.
4. **Code:** show `INSTRUCTIONS` and `run_agent` in `order_helper/agent.py`.
5. **Close:** "AI does the first draft. People make the final decision."

If you use practice mode, tell your team that the replies are scripted.

### Demo output

This is saved output from the auto demo in practice mode. The replies are scripted. The agent loop, tools and error handling are real.

![Five customer questions with every agent step and the draft reply](doc/images/05-demo-customers.png)

![Three errors: wrong order number, order system down, Claude not reachable](doc/images/06-demo-errors.png)

## 12. Tests

```
python -m unittest
```

The 14 tests check the tools, the skills, the agent loop, the error handling and all 8 demo cases. They use practice mode, so they are free, but they do not check the quality of real Claude replies.

## 13. Common problems

| Problem | Fix |
|---|---|
| `python` is not found | Try `python3`, or `py` on Windows |
| `No module named 'anthropic'` | Run `pip install -r requirements.txt` |
| Sign-in or API key error | Set `ANTHROPIC_API_KEY` again in the same terminal |
| Credit or billing error | Add credit at platform.claude.com |
| MCP import error | Run `pip install --upgrade "mcp>=2"` |

## 14. Not included yet

These course topics are not in the project. They are good next steps:

- **Built-in tools:** for example, web search for courier delays.
- **Extended thinking:** more reasoning for difficult complaints.
- **Context management:** shorten old messages in long chats.
- **Managed agents:** let Anthropic run the agent for long background jobs.
