---
name: fix-bugs
description: Find bugs, show each with its solution, and fix only the ones the user approves. Use when asked to review code for bugs or to fix bugs.
---

1. Use the `bug-finder` agent to review the code.
2. Show the user the numbered list with each solution. Then stop and wait.
3. Fix only the numbers the user approves. No approval means no change.
4. Work on a new branch.
5. For each approved bug, write the test first and see it fail. Then fix it.
6. Run `python -m unittest` and show the result. Never weaken a test.
7. Show what changed. Open a pull request only if the user asks.
