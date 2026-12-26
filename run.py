"""Runs the project for you. Windows: double-click run.bat. Others: python3 run.py"""
import importlib.util
import os
import subprocess
import sys
import time
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)

DEMO = [
    ("A late order", "Where is order 1002?"),
    ("No order number", "Where is my order?"),
    ("An order that does not exist", "Where is order 9999?"),
]


def auto_demo():
    """Play the whole demo without typing anything."""
    from order_helper.agent import run_agent
    from order_helper.practice import PracticeClient

    print("\nPRACTICE MODE: replies are scripted, not written by Claude.")
    for number, (title, question) in enumerate(DEMO, 1):
        print(f"\n===== {number}. {title} =====")
        print(f"Customer: {question}")
        time.sleep(1)
        draft, _ = run_agent(PracticeClient(), question)
        print(f"Draft reply: {draft}")
        time.sleep(1)
    print("\nIn the real app, a person now approves or rejects each draft.")


def real_claude():
    """Check the setup, then start the app with real Claude."""
    if importlib.util.find_spec("anthropic") is None:
        if input("The Claude library is missing. Install it now? (y/n): ").strip().lower() != "y":
            return
        if start("-m", "pip", "install", "-r", "requirements.txt") != 0:
            print("The install failed. Read the message above.")
            return
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("Your API key is not set. See 'Real Claude' in README.md.")
        return
    start("app.py")


def start(*command):
    return subprocess.run([sys.executable, *command]).returncode


def main():
    if "--demo" in sys.argv:
        auto_demo()
        return
    actions = {
        "1": auto_demo,
        "2": lambda: start("app.py", "--practice"),
        "3": real_claude,
        "4": lambda: start("-m", "unittest"),
    }
    while True:
        print("\nORDER HELP ASSISTANT")
        print("1. Auto demo (no typing, free)")
        print("2. Practice: type your own question (free)")
        print("3. Real Claude (needs an API key)")
        print("4. Run the tests")
        print("5. Exit")
        choice = input("Choose 1 to 5: ").strip()
        if choice == "5":
            return
        if choice in actions:
            actions[choice]()
        else:
            print("Please type a number from 1 to 5.")


if __name__ == "__main__":
    main()
