# Order Help Assistant

A customer asks about an order. Claude looks it up and drafts a reply. A person approves it.
All orders are made up, and no email is ever sent.

## 1. Rehearse (no key, no cost)

You need Python 3.10 or newer. Open a terminal in this folder:

```
python app.py --practice
```

Type `Where is order 1002?`. Practice mode uses scripted replies, not Claude.

## 2. Run it with real Claude

Get an API key and add credit at platform.claude.com, then:

```
pip install anthropic "mcp>=2"
```

Set your key in the same terminal:

- Mac or Linux: `export ANTHROPIC_API_KEY="your-key"`
- Windows PowerShell: `$env:ANTHROPIC_API_KEY="your-key"`

```
python app.py
```

Never put the key in the code or share it.

## 3. Where each course idea is

| Idea | Where to look |
|---|---|
| Delegation | Claude drafts, a person approves |
| Description | `INSTRUCTIONS` in `app.py` |
| Discernment | The y/n check in `app.py`, and `test_app.py` |
| Diligence | The "Drafted with AI" note; emails are hidden from the AI |
| API and agent loop | `run_agent` in `app.py` |
| Tools | `orders.py` |
| Model choice | `python compare_models.py` (uses a little credit) |
| MCP | `mcp_server.py` |
| Claude Code | Use it to add a feature (see below) |

## 4. Five-minute demo

1. **Late order:** ask `Where is order 1002?`. Point out the two tool calls, then approve.
2. **Missing number:** ask `Where is my order?`. It should ask for the number and not guess.
3. **Unknown order:** ask `Where is order 9999?`. Type `n` to show that a person can reject.
4. **Code:** show `INSTRUCTIONS` and `run_agent`.
5. **Close:** "AI does the first draft. People make the final decision."

## Extra: MCP and Claude Code

In this folder, connect the tools to Claude Code:

```
claude mcp add order-helper -- python mcp_server.py
```

Open `claude` and ask: `Use order-helper to check order 1002`.
Then try: `Add a tool to cancel an order, with tests`. Review its code before you keep it.

## Run the tests

```
python -m unittest
```
