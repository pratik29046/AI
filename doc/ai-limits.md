# AI limits checker

A tool that warns a person about weak spots in a draft reply. It is based on the course [AI capabilities and limitations](../course/ai-capabilities-and-limitations/README.md). It runs offline.

![The web page showing a warning](images/12-ai-limits-warning.png)

## Where it is used

| Place | What happens |
|---|---|
| `python app.py` | Warnings are printed before the y/n question |
| Web page | Warnings are shown under the draft |
| MCP | Claude Code can call `check_draft` on any draft |
| `python check_limits.py` | Tests 10 tricky cases and saves a report |
| GitHub | Runs the 10 cases on every change and every Monday |

## Run the automation

```
python check_limits.py
```

Or choose **9** in the menu. The report is `limits-output/report.html`. On GitHub, download `limits-output-...` from the Artifacts of a run.

## Add your own case

Add a line to `tests/limit_cases.csv`:

- `title`: a short name
- `question`: what the customer writes
- `draft`: a reply to check, or empty to let our offline agent write it
- `expected`: the limit that must be warned about, or empty for no warning

## What it cannot do

- It uses simple word and number rules, so it can miss problems and can warn without need.
- It does not block a reply. A person still decides.
- No warning does not mean the reply is correct.
