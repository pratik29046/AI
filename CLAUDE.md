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
- Developer skills: `add-tool`, `add-training-questions`. Hooks: `.claude/hooks/`.
- Course notes: `course/<course>/<module>.md`. Update them when the code they describe changes.

## Workflow

1. Explore and plan before you change more than one file.
2. Write or update a test for every change.
3. Run the tests and the demo, and show the output.
4. Use the `code-reviewer` agent before a commit, and `docs-checker` when commands or files change.
5. Work on a branch. Open a pull request into `main`.

## Rules

- The app, demo and tests must work with no internet and no `anthropic` library.
- Never send a reply without a person's approval.
- Never return a customer's email from a tool.
- Never put an API key in the code.
- Never edit `model.json` by hand. Run `python train.py`.
- Never make a test weaker to make it pass.
- Tools return `{"error": "..."}` instead of crashing.
- Run the tests after every change.
- Use simple English in the guides.
