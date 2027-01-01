# Order Help Assistant

A small AI agent that runs **fully offline**. A customer asks about an order, the agent looks it up and drafts a reply, and a person approves it. Claude is optional.

All orders are made up. The project never sends an email.

**Contents:** [Quick start](#1-quick-start) · [How it works](#2-how-it-works) · [Agent](#3-the-agent) · [Tools](#4-the-tools) · [Skills](#5-skills) · [MCP](#6-mcp) · [Models](#7-choosing-a-model) · [Safety](#8-safety) · [Folders](#9-folder-structure) · [Course ideas](#10-course-ideas-in-this-project) · [Demo](#11-five-minute-demo) · [Tests](#12-tests) · [Problems](#13-common-problems) · [Next steps](#14-not-included-yet)

## Course badges

Completed by Pratik Vitthal Pawade on Claude Academy. Click a badge to check it.

| AI Fluency | Claude Platform 101 | Claude Code 101 | AI limits |
|:---:|:---:|:---:|:---:|
| [![AI Fluency: Framework and foundations completion badge, presented to Pratik Vitthal Pawade](course/badges/ai-fluency.png)](https://academy.claude.com/verify/783817308d8d0ff0d874a80744459c97) | [![Claude Platform 101 completion badge, presented to Pratik Vitthal Pawade](course/badges/claude-platform-101.png)](https://academy.claude.com/verify/5487fdc9f14f7a50185d677a1e9a9f81) | [![Claude Code 101 completion badge, presented to Pratik Vitthal Pawade](course/badges/claude-code-101.png)](https://academy.claude.com/verify/523aef3edd6a83331374f52cd513f35f) | [![AI capabilities and limitations completion badge, presented to Pratik Vitthal Pawade](course/badges/ai-capabilities-and-limitations.png)](https://academy.claude.com/verify/ee291159c1dc81d54382b144b1c19345) |
| 23 December 2026 · [Verify](https://academy.claude.com/verify/783817308d8d0ff0d874a80744459c97) | 23 December 2026 · [Verify](https://academy.claude.com/verify/5487fdc9f14f7a50185d677a1e9a9f81) | 1 January 2027 · [Verify](https://academy.claude.com/verify/523aef3edd6a83331374f52cd513f35f) | 1 January 2027 · [Verify](https://academy.claude.com/verify/ee291159c1dc81d54382b144b1c19345) |

See [what each course added to this project](course/README.md#what-each-course-added-to-this-project).

## Course modules

Every module of all four courses has its own page in [course/](course/README.md).

- **[AI Fluency](course/ai-fluency/README.md):** [Why AI Fluency?](course/ai-fluency/01-why-ai-fluency.md) · [The 4D Framework](course/ai-fluency/02-the-4d-framework.md) · [How AI works, and its limits](course/ai-fluency/03-how-ai-works.md) · [Delegation](course/ai-fluency/04-delegation.md) · [Description](course/ai-fluency/05-description.md) · [Prompting techniques](course/ai-fluency/06-prompting-techniques.md) · [Discernment](course/ai-fluency/07-discernment.md) · [The Description-Discernment loop](course/ai-fluency/08-description-discernment-loop.md) · [Diligence](course/ai-fluency/09-diligence.md)
- **[Claude Platform 101](course/claude-platform-101/README.md):** [What is the Claude Platform?](course/claude-platform-101/01-claude-platform.md) · [Your first API call](course/claude-platform-101/02-first-api-call.md) · [Choosing the right model](course/claude-platform-101/03-choosing-a-model.md) · [The agent loop](course/claude-platform-101/04-agent-loop.md) · [Tool use](course/claude-platform-101/05-tool-use.md) · [Thinking](course/claude-platform-101/06-thinking.md) · [Built-in tools](course/claude-platform-101/07-built-in-tools.md) · [Skills](course/claude-platform-101/08-skills.md) · [MCP](course/claude-platform-101/09-mcp.md) · [Context management](course/claude-platform-101/10-context-management.md) · [Managed agents](course/claude-platform-101/11-managed-agents.md) · [Building your first managed agent](course/claude-platform-101/12-first-managed-agent.md) · [Building with Claude Code](course/claude-platform-101/13-claude-code.md)
- **[Claude Code 101](course/claude-code-101/README.md):** [What is Claude Code?](course/claude-code-101/01-what-is-claude-code.md) · [How Claude Code works](course/claude-code-101/02-how-it-works.md) · [Installing Claude Code](course/claude-code-101/03-installing.md) · [Your first prompt](course/claude-code-101/04-first-prompt.md) · [Explore, plan, code, commit](course/claude-code-101/05-explore-plan-code-commit.md) · [Context management](course/claude-code-101/06-context-management.md) · [Code review](course/claude-code-101/07-code-review.md) · [The CLAUDE.md file](course/claude-code-101/08-claude-md.md) · [Subagents](course/claude-code-101/09-subagents.md) · [Skills](course/claude-code-101/10-skills.md) · [MCP](course/claude-code-101/11-mcp.md) · [Hooks](course/claude-code-101/12-hooks.md)
- **[AI capabilities and limitations](course/ai-capabilities-and-limitations/README.md):** [Introduction](course/ai-capabilities-and-limitations/01-introduction.md) · [What we mean by AI](course/ai-capabilities-and-limitations/02-what-we-mean-by-ai.md) · [How AI gets its character](course/ai-capabilities-and-limitations/03-how-ai-gets-its-character.md) · [Next token prediction](course/ai-capabilities-and-limitations/04-next-token-prediction.md) · [Practice: next token prediction](course/ai-capabilities-and-limitations/05-practice-prediction.md) · [Knowledge](course/ai-capabilities-and-limitations/06-knowledge.md) · [Practice: knowledge](course/ai-capabilities-and-limitations/07-practice-knowledge.md) · [Working memory](course/ai-capabilities-and-limitations/08-working-memory.md) · [Practice: working memory](course/ai-capabilities-and-limitations/09-practice-working-memory.md) · [Steerability](course/ai-capabilities-and-limitations/10-steerability.md) · [Practice: steerability](course/ai-capabilities-and-limitations/11-practice-steerability.md) · [When properties collide](course/ai-capabilities-and-limitations/12-when-properties-collide.md) · [Next steps](course/ai-capabilities-and-limitations/13-next-steps.md)

## Work on this project with Claude Code

Rules, hooks, skills, subagents and MCP are already set up. Start with **[doc/claude-code-guide.md](doc/claude-code-guide.md)**. It has a full example that you can copy, from plan to commit.


**Find and fix bugs:** open `claude` in this folder and type `/fix-bugs`. It lists the bugs with solutions and waits for your approval before changing anything.

**Secure support desk:** a database, a security gate that masks personal data, logins, a dashboard and Docker. Run `python desk.py`. See [doc/secure-desk.md](doc/secure-desk.md).

## 1. Quick start

You need Python 3.10 or newer.

### Auto run (easiest)

- **Windows:** double-click `run.bat`
- **Mac or Linux:** run `python3 run.py`

A menu opens. Choose **1** and our offline agent answers 8 customer cases, including 3 with errors. The output opens as a web page.

To start the demo directly, without the menu: `python run.py --demo`

### Ask your own question (offline)

```
python app.py
```

Type `Where is order 1002?`. This needs no internet, no key and nothing to install.

### Open the web page (offline)

```
python web.py
```

![The web page](doc/images/09-web-page.png)

Playwright tests this page and can play a demo by itself. See [doc/playwright.md](doc/playwright.md).

### Train our agent (offline)

```
python train.py
```

See [doc/offline-agent.md](doc/offline-agent.md).

### Use Claude (optional)

1. Get an API key and add credit at platform.claude.com.
2. Install the libraries: `pip install -r requirements.txt`
3. Set your key in the same terminal:
   - Mac or Linux: `export ANTHROPIC_API_KEY="your-key"`
   - Windows PowerShell: `$env:ANTHROPIC_API_KEY="your-key"`
4. Run `python app.py --claude`, or start `python run.py` from that terminal and choose **4** for the 8 cases.

If Claude cannot be reached, our offline agent takes over. Never put the key in the code or on GitHub.

## 2. How it works

![Flow from the customer's question to an approved reply](doc/images/01-project-flow.png)

See all the pictures in [doc/how-it-works.md](doc/how-it-works.md).

## 3. The agent

The same agent loop can use two "brains":

| Brain | Start it with | Needs internet? |
|---|---|---|
| **Our own trained model** (default) | `python app.py` | No |
| **Claude** (optional) | `python app.py --claude` | Yes |

[How our offline agent works, how good it is, and how to teach it](doc/offline-agent.md)

![Our offline agent](doc/images/07-offline-agent.png)

Sections 3 to 7 below explain the loop, tools and skills as Claude uses them. Our offline agent uses the same loop and the tools `get_order` and `get_late_policy`. It does not load skills. Its sentences are in `order_helper/offline/replies.json`.

### The loop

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
- **Add one:** create `.claude/skills/your-skill/SKILL.md` with a name and description at the top. Then add its name to `REPLY_SKILLS` in `order_helper/skills.py` and to the test in `tests/test_app.py`.
- **Claude Code** finds the same skills by itself. Two more skills, `add-tool` and `add-training-questions`, are only for developing with Claude Code.

## 6. MCP

**MCP (Model Context Protocol)** is a standard way to connect AI apps to tools. It is a bit like a USB port: build the connection once, and many apps can use it.

`mcp_server.py` shares `get_order`, `get_late_policy` and `check_draft` through MCP. It does not share the skills.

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
| Claude cannot be reached | The app shows the error, and our offline agent takes over |
| Our model is not sure | A person is asked to read the question |
| The agent never stops | It stops after 8 steps |
| The API key leaks | The key is read from the computer, not from the code |

This is a demo. Before real use it needs a real database, a login, and a check that the customer owns the order.

## AI limits checker

Every draft is checked for the four limits of generative AI, and the person sees a warning before approving.

| Limit | The checker warns about |
|---|---|
| Next token prediction | A number, date, link or offer that no tool gave |
| Knowledge | A question about price, courier, stock and similar |
| Working memory | A very long message, or two order numbers |
| Steerability | Hidden instructions, or two questions |

Run the automatic check with `python check_limits.py`, or choose **9** in the menu. See [doc/ai-limits.md](doc/ai-limits.md).

## 9. Folder structure

```
AI/
├── .claude/                Settings for Claude Code
│   ├── settings.json       What Claude Code may run or read
│   ├── agents/
│   │   ├── bug-finder.md       Finds bugs and proposes fixes
│   │   ├── code-reviewer.md    Reviews code changes
│   │   └── docs-checker.md     Checks that guides match the code
│   ├── hooks/
│   │   ├── guard.py            Blocks dangerous actions
│   │   └── run_tests.py        Runs the tests after each edit
│   └── skills/
│       ├── add-tool/               For developers
│       ├── add-training-questions/ For developers
│       ├── fix-bugs/               Fixes only the bugs you approve
│       ├── order-reply/            Used by the app
│       └── complaint-reply/        Used by the app
│
├── .github/                Settings for GitHub
│   ├── workflows/
│   │   └── tests.yml       Runs the tests on every change
│   ├── ISSUE_TEMPLATE/
│   │   └── bug_report.md   Form for reporting a bug
│   └── pull_request_template.md    Checklist before merging
│
├── .mcp.json               Connects Claude Code to our tools
├── .gitignore              Files Git must not save
├── CLAUDE.md               Project rules for Claude Code
├── run.bat                 Start here on Windows: double-click it
├── run.py                  Menu with the auto demo
├── desk.py                 Support desk: database, security gate, dashboard
├── Dockerfile              Runs the desk in Docker (with compose.yaml)
├── samples/                Made-up messages in a CSV file
├── check_limits.py         Tests tricky messages against the 4 AI limits
├── train.py                Trains our offline model
├── app.py                  The app: asks the question, shows the draft, y/n check
├── compare_models.py       Compares three Claude models
├── mcp_server.py           Shares the tools through MCP
├── web.py                  Opens the web page
├── requirements.txt        Libraries for Claude and MCP (optional)
├── requirements-dev.txt    Playwright, for the browser tests
├── README.md               This guide
│
├── order_helper/           The main code
│   ├── __init__.py         Marks the folder as a Python package
│   ├── agent.py            Claude's instructions and the agent loop
│   ├── tools.py            The tools and the tool list
│   ├── checks.py           Warns about the 4 AI limits
│   ├── db.py, vault.py     Database and encryption
│   ├── gate.py             Masks and blocks personal data
│   ├── pipeline.py         One message from start to finish
│   ├── llm.py, users.py    Local LLM or Claude, and logins
│   ├── server.py           The desk's web server (desk_page.html)
│   ├── skills.py           Finds and loads the skills
│   ├── data.py             Made-up orders
│   ├── demo.py             The 8 demo cases and the output page
│   ├── web.py              The web server
│   ├── web_page.html       The web page
│   └── offline/            Our own agent, no Claude needed
│       ├── model.py            Our trained model
│       ├── client.py           Rules and replies
│       ├── replies.json        Ready sentences: edit these
│       ├── training_data.csv   Example questions
│       └── model.json          What the model learned
│
├── course/                 One page for each course module
│   ├── README.md           List of all courses
│   ├── ai-fluency/         9 modules: delegation, description and more
│   ├── claude-platform-101/    13 modules: agent loop, tools, MCP and more
│   ├── claude-code-101/    12 modules: planning, review, hooks and more
│   ├── ai-capabilities-and-limitations/    13 modules: the 4 AI limits
│   └── badges/             Course completion badges
│
├── doc/
│   ├── secure-desk.md      The support desk and security gate
│   ├── ai-limits.md        The AI limits checker
│   ├── how-it-works.md     The project in pictures
│   ├── offline-agent.md    How our offline agent works
│   ├── claude-code-guide.md    How we use Claude Code
│   ├── playwright.md       The web page and the browser tests
│   ├── demo-output.html    Saved output of the demo
│   └── images/             Flow and output pictures
│
├── e2e/                    Playwright
│   ├── run_tests.py        Runs the browser tests and makes the report
│   ├── test_web_page.py    12 browser tests
│   └── show_demo.py        Plays a demo in the browser
│
└── tests/
    ├── __init__.py         Marks the folder as a Python package
    ├── test_app.py         31 automatic tests
    ├── test_secure.py      Database, gate and login tests
    ├── limit_cases.csv     Tricky cases for the checker
    └── check_questions.csv    Extra questions to test the model
```

**Simple rule:** files you run are at the top. Code they use is in `order_helper/`. Everything for Claude Code is in `.claude/`, `CLAUDE.md` and `.mcp.json`. Everything for GitHub is in `.github/`. Run every command from the top folder.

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
| Claude Code 101 | Plan, code, review, commit | `doc/claude-code-guide.md` |
| Claude Code 101 | Subagents and skills | `.claude/agents/` and `.claude/skills/` |
| Claude Code 101 | Hooks | `.claude/hooks/` and `.claude/settings.json` |
| AI capabilities and limitations | The 4 limits | `order_helper/checks.py` and `check_limits.py` |

## 11. Five-minute demo

Short on time? Use the auto demo: `python run.py --demo`. To show it yourself:

1. **Late order:** ask `Where is order 1002?`. Point out the two tool calls, then approve.
2. **Missing number:** ask `Where is my order?`. It should ask for the number and not guess.
3. **Unknown order:** ask `Where is order 9999?`. Type `n` to show that a person can reject.
4. **Code:** show `INSTRUCTIONS` and `run_agent` in `order_helper/agent.py`.
5. **Close:** "AI does the first draft. People make the final decision."

For an offline demo, turn off Wi-Fi first. It still works.

### Demo output

This is saved output from our offline agent. No internet and no Claude.

![Five customer questions with every agent step and the draft reply](doc/images/05-demo-customers.png)

![Three errors: wrong order number, order system down, online AI not reachable](doc/images/06-demo-errors.png)

## 12. Tests

```
python -m unittest
```

The 49 tests check the tools, the skills, the Claude Code hooks, the web server, our model, the offline agent, the error handling and all 8 demo cases. They need no internet. They do not check the quality of Claude's replies.

**On GitHub:** `.github/workflows/tests.yml` runs the tests, the demo the AI limits check and the 14 browser tests on Linux and Windows each time `main` changes, someone opens a pull request, and every Monday. See the results in the [Actions tab](https://github.com/pratik29046/AI/actions). It needs no API key.

**Playwright output:** choose **8** in the menu, or open `playwright-output/report.html`. See [where to check the output](doc/playwright.md#5-where-to-check-the-output).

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
