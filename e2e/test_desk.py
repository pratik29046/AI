"""Browser test of the review desk: one message from start to finish."""
import os
import tempfile
import threading
import unittest
from importlib.util import find_spec
from pathlib import Path
from unittest.mock import patch

from playwright.sync_api import expect, sync_playwright

PASSWORD = "only-for-this-test"


@unittest.skipUnless(find_spec("cryptography"), "needs requirements-secure.txt")
class DeskPageTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        for patcher in (patch.dict(os.environ, {"ORDER_DB": str(root / "shop.db"),
                                                "ORDER_BRAIN": "offline"}),
                        patch("order_helper.agent.APPROVED_FILE", root / "approved.txt")):
            patcher.start()
            self.addCleanup(patcher.stop)
        from order_helper import users
        from order_helper.server import make_server
        users.add("boss", "supervisor", PASSWORD)
        users.add("agent", "agent", PASSWORD)
        server = make_server()
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        playwright = sync_playwright().start()
        self.addCleanup(playwright.stop)
        browser = playwright.chromium.launch()
        self.addCleanup(browser.close)
        self.page = browser.new_page()
        self.page.goto(f"http://127.0.0.1:{server.server_port}/")

    def sign_in(self, name):
        self.page.fill("#name", name)
        self.page.fill("#password", PASSWORD)
        self.page.click("#login button")
        expect(self.page.locator("#desk")).to_be_visible()

    def send(self):
        self.page.fill("#text", "I am Ravi Kumar, phone 9876500002, refund order 1002 please")
        self.page.click("#new button")
        expect(self.page.locator("#detail")).to_be_visible()

    def picture(self, name):
        if os.environ.get("TEST_PICTURES"):
            self.page.screenshot(path=f"{os.environ['TEST_PICTURES']}/{name}.png", full_page=True)

    def test_agent_sees_masked_data_only(self):
        self.sign_in("agent")
        self.send()
        expect(self.page.locator("#masked")).to_contain_text("PHONE_1")
        expect(self.page.locator("body")).not_to_contain_text("9876500002")
        expect(self.page.locator("body")).not_to_contain_text("Ravi Kumar")
        self.page.click("#reveal")
        expect(self.page.get_by_role("status")).to_contain_text("Only a supervisor")
        self.page.click("#approve")
        expect(self.page.locator("#title")).to_contain_text("approved")
        self.picture("test_agent_sees_masked_data_only")

    def test_supervisor_can_see_real_values_and_it_is_logged(self):
        self.sign_in("boss")
        self.send()
        self.page.click("#reveal")
        expect(self.page.locator("#original")).to_contain_text("9876500002")
        expect(self.page.locator("#log")).to_contain_text("real data viewed")
        self.picture("test_supervisor_can_see_real_values_and_it_is_logged")


if __name__ == "__main__":
    unittest.main()
