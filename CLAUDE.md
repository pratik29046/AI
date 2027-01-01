# Order Help Assistant

A demo agent that drafts replies about made-up orders. A person approves every reply.

## Commands

- Run the tests: `python -m unittest`
- Run the 8-case demo: `python run.py --demo`
- Open the web page: `python web.py`
- Run the browser tests: `python e2e/run_tests.py --no-open` (needs `requirements-dev.txt`)
- Open the secure desk: `python desk.py` (needs `requirements-secure.txt`)
- Check the 4 AI limits: `python check_limits.py`
- Ask the offline agent: `python app.py` (default, no Claude)
- Train the offline model: `python train.py`
- Use Claude: `python app.py --claude`

## Where things go

- Agent loop and Claude's instructions: `order_helper/agent.py`
- Tools: `order_helper/tools.py`. Add new ones to `TOOLS` and `run_tool`.
- Reply procedures: `.claude/skills/<name>/SKILL.md`. The app loads these too.
- Secure desk: `order_helper/gate.py`, `pipeline.py`, `server.py`, `db.py`. Guide: `doc/secure-desk.md`
- Reply warnings: `order_helper/checks.py`. Cases: `tests/limit_cases.csv`. Guide: `doc/ai-limits.md`
- Our offline agent: `order_helper/offline/`. Guide: `doc/offline-agent.md`
- Web page: `order_helper/web.py` and `web_page.html`. Browser tests: `e2e/`. Guide: `doc/playwright.md`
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
- `web.py` must listen only on `127.0.0.1`. It has no login.
- The desk listens on `127.0.0.1`. Only Docker may change this, with the port published to `127.0.0.1`.
- No text goes to an LLM without passing `gate.py`. Use made-up data only.
- Never put an API key in the code.
- Never edit `model.json` by hand. Run `python train.py`.
- Never make a test weaker to make it pass.
- Tools return `{"error": "..."}` instead of crashing.
- Run the tests after every change.
- Use simple English in the guides.
