"""Runs the project for you. Windows: double-click run.bat. Others: python3 run.py"""
import importlib.util
import os
import subprocess
import sys
import webbrowser
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)


def demo(open_page=True):
    """Play all 8 cases with our offline agent."""
    from order_helper.demo import run_demo
    from order_helper.offline.client import OfflineClient

    _, page = run_demo(OfflineClient())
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
        print("Your API key is not set. See 'Use Claude (optional)' in README.md.")
        return False
    return True


def real_demo():
    """Play all 8 cases with real Claude. Uses a little credit."""
    if ready_for_claude():
        import anthropic
        from order_helper.demo import run_demo

        _, page = run_demo(anthropic.Anthropic(), real=True)
        webbrowser.open(page.as_uri())


def browser(*command):
    """Run a Playwright script. Offer to install Playwright the first time."""
    if importlib.util.find_spec("playwright") is None:
        if input("Playwright is missing. Install it now? It needs internet once. (y/n): "
                 ).strip().lower() != "y":
            return
        if start("-m", "pip", "install", "-r", "requirements-dev.txt") != 0 \
                or start("-m", "playwright", "install", "chromium") != 0:
            print("The install failed. Read the message above.")
            return
    start(*command)


def limits():
    start("check_limits.py")
    report = Path("limits-output/report.html").resolve()
    if report.exists():
        webbrowser.open(report.as_uri())


def desk(*command):
    """Run the desk. Offer to install the encryption library the first time."""
    if importlib.util.find_spec("cryptography") is None:
        if input("The encryption library is missing. Install it now? It needs internet once. (y/n): "
                 ).strip().lower() != "y":
            return
        if start("-m", "pip", "install", "-r", "requirements-secure.txt") != 0:
            print("The install failed. Read the message above.")
            return
    try:
        start("desk.py", *command)
    except KeyboardInterrupt:
        pass


def start(*command):
    return subprocess.run([sys.executable, *command]).returncode


def main():
    if "--demo" in sys.argv:
        demo(open_page=False)
        return
    menu = [
        ("Auto demo: 8 cases with errors (offline)", demo),
        ("Ask our agent your own question (offline)", lambda: start("app.py")),
        ("Train our agent (offline)", lambda: start("train.py")),
        ("Auto demo with Claude (optional, needs internet and an API key)", real_demo),
        ("Run the tests", lambda: start("-m", "unittest")),
        ("Open the web page (offline)", lambda: start("web.py")),
        ("Watch the browser demo (Playwright)", lambda: browser("e2e/show_demo.py")),
        ("Run the browser tests and open the report (Playwright)",
         lambda: browser("e2e/run_tests.py")),
        ("Check the 4 AI limits and open the report (offline)", limits),
        ("Open the secure support desk (database and security gate)", desk),
        ("Put the sample CSV messages into the desk", lambda: desk("intake")),
    ]
    while True:
        print("\nORDER HELP ASSISTANT")
        for number, (title, _) in enumerate(menu, 1):
            print(f"{number}. {title}")
        exit_number = len(menu) + 1
        print(f"{exit_number}. Exit")
        choice = input(f"Choose 1 to {exit_number}: ").strip()
        if choice == str(exit_number):
            return
        if choice in [str(number) for number in range(1, exit_number)]:
            menu[int(choice) - 1][1]()
        else:
            print(f"Please type a number from 1 to {exit_number}.")


if __name__ == "__main__":
    main()
