"""Runs after Claude Code edits a file. If the tests fail, Claude is told why."""
import json
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
CODE = (".py", ".json", ".csv")

if __name__ == "__main__":
    path = str(json.load(sys.stdin).get("tool_input", {}).get("file_path", ""))
    if path.endswith(CODE):
        result = subprocess.run([sys.executable, "-m", "unittest"], cwd=PROJECT,
                                capture_output=True, text=True)
        if result.returncode != 0:
            print("The tests fail after this edit:\n" + result.stderr[-3000:],
                  file=sys.stderr)
            sys.exit(2)
