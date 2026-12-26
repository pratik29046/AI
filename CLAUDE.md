# Order Help Assistant

A demo agent that drafts replies about made-up orders. A person approves every reply.

## Commands

- Run the tests: `python -m unittest`
- Run the 8-case demo: `python run.py --demo`
- Ask the offline agent: `python app.py` (default, no Claude)
- Train the offline model: `python train.py`
- Use Claude: `python app.py --claude`

## Where things go

- Agent loop and Claude's instructions: `order_helper/agent.py`
- Tools: `order_helper/tools.py`. Add new ones to `TOOLS` and `run_tool`.
- Reply procedures: `.claude/skills/<name>/SKILL.md`. The app loads these too.
- Our offline agent: `order_helper/offline/`. Guide: `doc/offline-agent.md`
- Course notes: `course/<course>/<module>.md`. Update them when the code they describe changes.

## Rules

- The app, demo and tests must work with no internet and no `anthropic` library.
- Never send a reply without a person's approval.
- Never return a customer's email from a tool.
- Never put an API key in the code.
- Tools return `{"error": "..."}` instead of crashing.
- Run the tests after every change.
- Use simple English in the guides.
