"""Run: python -m unittest"""
import unittest

from app import run_agent
from orders import get_late_policy, get_order, run_tool
from practice import PracticeClient


class ToolTests(unittest.TestCase):
    def test_late_order(self):
        self.assertEqual(get_order("1002")["days_late"], 5)

    def test_delivered_order_is_not_late(self):
        self.assertEqual(get_order("1003")["days_late"], 0)

    def test_email_is_never_shared(self):
        self.assertNotIn("email", get_order("1001"))

    def test_unknown_order(self):
        self.assertIn("error", get_order("9999"))

    def test_policy(self):
        self.assertIn("No offer", get_late_policy(0)["offer"])
        self.assertEqual(get_late_policy(3)["offer"], "Apology only")
        self.assertIn("free delivery", get_late_policy(4)["offer"])

    def test_bad_tool_requests(self):
        self.assertIn("error", run_tool("delete_order", {}))
        self.assertIn("error", run_tool("get_order", {}))


class LoopTests(unittest.TestCase):
    def ask(self, question):
        return run_agent(PracticeClient(), question, show=False)[0]

    def test_late_order_uses_both_tools(self):
        self.assertIn("free delivery", self.ask("Where is order 1002?"))

    def test_missing_number(self):
        self.assertIn("order number", self.ask("Where is my order?"))


if __name__ == "__main__":
    unittest.main()
