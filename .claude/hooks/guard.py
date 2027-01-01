"""Runs before Claude Code edits a file or runs a command.

Exit code 0 lets the action continue. Exit code 2 blocks it and tells Claude why.
"""
import json
import re
import sys

API_KEY = re.compile(r"sk-ant-[A-Za-z0-9_-]{20,}")
RISKY_COMMANDS = {
    r"\brm\s+(-\w*r\w*f|-\w*f\w*r|-r\s+-f|-f\s+-r)\b": "deletes a whole folder",
    r"\bRemove-Item\b(?=.*-Recurse)(?=.*-Force)": "deletes a whole folder",
    r"\bgit\s+push\b.*(\s--force\b|\s-f\b)": "can destroy your team's work",
    r"\bgit\s+add\b.*(my_examples\.csv|approved_replies\.txt|\.env\b)": "adds private data to Git",
}


def problem(tool_input):
    """Return the reason to block, or an empty string."""
    if API_KEY.search(json.dumps(tool_input)):
        return "This contains an API key. Use the ANTHROPIC_API_KEY variable."

    path = str(tool_input.get("file_path", "")).replace("\\", "/")
    name = path.rsplit("/", 1)[-1]
    if name == ".env" or name.startswith(".env."):
        return "Do not write .env files. A person sets the keys."
    if path.endswith("offline/model.json"):
        return "Do not edit model.json by hand. Run: python train.py"

    command = str(tool_input.get("command", ""))
    for pattern, reason in RISKY_COMMANDS.items():
        if re.search(pattern, command, re.IGNORECASE):
            return f"This command {reason}. Ask a person to run it."
    return ""


if __name__ == "__main__":
    reason = problem(json.load(sys.stdin).get("tool_input", {}))
    if reason:
        print(f"Blocked: {reason}", file=sys.stderr)
        sys.exit(2)
