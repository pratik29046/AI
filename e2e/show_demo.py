"""Watch Playwright use our page by itself: python e2e/show_demo.py

Good for meetings. Add --fast --hidden to check it without a window.
"""
import sys
import tempfile
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from playwright.sync_api import sync_playwright  # noqa: E402

from order_helper import agent  # noqa: E402
from order_helper.web import make_server  # noqa: E402

CASES = [
    ("A late order", "Where is order 1002? It should be here by now.", "Approve"),
    ("No order number", "Where is my order?", "Approve"),
    ("An upset customer", "Order 1002 is late again! I want a refund!", "Approve"),
    ("A wrong order number", "Where is order 9999?", "Reject"),
]


def main():
    fast = "--fast" in sys.argv
    pause = 0 if fast else 2500
    server = make_server()
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with tempfile.TemporaryDirectory() as folder, sync_playwright() as playwright:
        agent.APPROVED_FILE = Path(folder) / "approved.txt"  # a demo saves nothing real
        browser = playwright.chromium.launch(headless="--hidden" in sys.argv)
        page = browser.new_page(viewport={"width": 1000, "height": 850})
        page.goto(f"http://127.0.0.1:{server.server_port}")
        for number, (title, question, choice) in enumerate(CASES, 1):
            print(f"{number}. {title}: {question}")
            box = page.get_by_label("Customer question")
            box.fill("")
            box.press_sequentially(question, delay=0 if fast else 45)
            page.get_by_role("button", name="Ask the agent").click()
            button = page.get_by_role("button", name=choice, exact=True)
            button.scroll_into_view_if_needed()
            page.wait_for_timeout(pause)
            print(f"   Draft: {page.locator('#draft').inner_text()}")
            button.click()
            page.locator("#choice").wait_for(state="hidden")
            page.wait_for_timeout(pause)
            print(f"   {choice}: {page.get_by_role('status').inner_text()}")
        browser.close()
    server.shutdown()
    print("The browser demo is finished.")


if __name__ == "__main__":
    main()
