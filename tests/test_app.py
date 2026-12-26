"""Run: python -m unittest"""
import unittest
from unittest.mock import patch

from order_helper.agent import run_agent
from order_helper.demo import CASES, BrokenOrders, run_case
from order_helper.practice import PracticeClient
from order_helper.skills import SKILLS, load_skill
from order_helper.tools import get_late_policy, get_order, run_tool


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


class SkillTests(unittest.TestCase):
    def test_both_skills_are_found(self):
        self.assertEqual(set(SKILLS), {"order-reply", "complaint-reply"})

    def test_skill_steps_load(self):
        self.assertIn("days late", load_skill("order-reply")["steps"])

    def test_unknown_skill(self):
        self.assertIn("error", load_skill("../secret"))


class LoopTests(unittest.TestCase):
    def ask(self, question):
        return run_agent(PracticeClient(), question, show=False)[0]

    def test_late_order_gets_the_offer(self):
        self.assertIn("free delivery", self.ask("Where is order 1002?"))

    def test_missing_number(self):
        self.assertIn("order number", self.ask("Where is my order?"))

    def test_upset_customer_loads_both_skills(self):
        steps = []
        run_agent(PracticeClient(), "Order 1002 is late, refund!", show=False, steps=steps)
        skills = [i["name"] for name, i, _ in steps if name == "load_skill"]
        self.assertEqual(skills, ["order-reply", "complaint-reply"])


class ErrorTests(unittest.TestCase):
    def test_order_system_down_gives_an_error_not_a_crash(self):
        with patch("order_helper.tools.ORDERS", BrokenOrders()):
            self.assertIn("not available", run_tool("get_order", {"order_id": "1001"})["error"])

    def test_every_demo_case(self):
        for case in CASES:
            with self.subTest(case[0]):
                self.assertTrue(run_case(PracticeClient(), *case)["passed"])


if __name__ == "__main__":
    unittest.main()
