---
name: add-tool
description: How to add a new tool to the order assistant. Use when someone asks for a new tool, lookup or action for the agent.
---

# Add a tool

1. Write the function in `order_helper/tools.py`. Follow the style of `get_late_policy`.
2. Return a dictionary. If something is wrong, return `{"error": "..."}`. Do not crash.
3. Never return a customer's email or other private data.
4. Add the tool to `TOOLS`. The description must say what it does and when to use it.
5. Add it to `run_tool`.
6. Decide if the offline agent needs it. If yes, add a rule in `order_helper/offline/client.py` and a sentence in `replies.json`.
7. If other apps need it, add it to `mcp_server.py`.
8. Add tests in `tests/test_app.py`: one normal case and one error case.
9. Run `python -m unittest` and `python run.py --demo`, and show the output.
10. Update the tool table in `README.md`.
