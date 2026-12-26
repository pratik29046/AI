"""Runs the project for you. Windows: double-click run.bat. Others: python3 run.py"""
import importlib.util
import os
import subprocess
import sys
import webbrowser
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)


def demo(open_page=True):
    """Play all 8 cases without typing anything."""
    from order_helper.demo import run_demo
    from order_helper.practice import PracticeClient

    _, page = run_demo(PracticeClient())
    if open_page:
        webbrowser.open(page.as_uri())


def ready_for_claude():
    """Check that the library and the API key are there."""
    if importlib.util.find_spec("anthropic") is None:
        if input("The Claude library is missing. Install it now? (y/n): ").strip().lower() != "y":
            return False
        if start("-m", "pip", "install", "-r", "requirements.txt") != 0:
            print("The install failed. Read the message above.")
            return False
        importlib.invalidate_caches()
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("Your API key is not set. See 'Real Claude' in README.md.")
        return False
    return True


def real_demo():
    """Play all 8 cases with real Claude. Uses a little credit."""
    if ready_for_claude():
        import anthropic
        from order_helper.demo import run_demo

        _, page = run_demo(anthropic.Anthropic(), real=True)
        webbrowser.open(page.as_uri())


def real_app():
    if ready_for_claude():
        start("app.py")


def start(*command):
    return subprocess.run([sys.executable, *command]).returncode


def main():
    if "--demo" in sys.argv:
        demo(open_page=False)
        return
    menu = [
        ("Auto demo: 8 cases with errors (free)", demo),
        ("Practice: type your own question (free)", lambda: start("app.py", "--practice")),
        ("Auto demo with real Claude (needs an API key)", real_demo),
        ("Real Claude: type your own question (needs an API key)", real_app),
        ("Run the tests", lambda: start("-m", "unittest")),
    ]
    while True:
        print("\nORDER HELP ASSISTANT")
        for number, (title, _) in enumerate(menu, 1):
            print(f"{number}. {title}")
        print("6. Exit")
        choice = input("Choose 1 to 6: ").strip()
        if choice == "6":
            return
        if choice in ("1", "2", "3", "4", "5"):
            menu[int(choice) - 1][1]()
        else:
            print("Please type a number from 1 to 6.")


if __name__ == "__main__":
    main()
