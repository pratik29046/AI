"""Run: python -m unittest"""
import unittest
from pathlib import Path
from unittest.mock import patch

from order_helper.agent import draft_reply, run_agent
from order_helper.demo import CASES, BrokenClaude, BrokenOrders, run_case
from order_helper.offline import model
from order_helper.offline.client import OfflineClient, write_reply
from order_helper.skills import SKILLS, load_skill
from order_helper.tools import get_late_policy, get_order, run_tool


def ask(question):
    return run_agent(OfflineClient(), question, show=False)[0]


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


class ModelTests(unittest.TestCase):
    def test_new_questions(self):
        """Questions that are not in the training data."""
        questions = model.read_examples(Path(__file__).parent / "check_questions.csv")
        self.assertGreaterEqual(model.accuracy(model.load(), questions), 0.85)

    def test_training_learns(self):
        weights = model.train([("I want my money back", "refund"), ("hello", "other")])
        self.assertEqual(model.classify("money back", weights)[0], "refund")

    def test_empty_text_is_not_sure(self):
        self.assertLess(model.classify("")[1], 0.5)


class OfflineAgentTests(unittest.TestCase):
    def test_no_network_is_used(self):
        with patch("socket.socket", side_effect=AssertionError("network used")):
            self.assertIn("free delivery", ask("Where is order 1002?"))

    def test_missing_number(self):
        self.assertIn("order number", ask("Where is my order?"))

    def test_refund_is_never_promised(self):
        for order in ("1001", "1002", "1003"):
            self.assertIn("team member needs to decide", ask(f"I want a refund for order {order}"))

    def test_unclear_question_goes_to_a_person(self):
        self.assertIn("team member", ask("qwx zzk vvv"))

    def test_every_kind_and_order_gives_a_full_reply(self):
        for kind in model.KINDS:
            for number in ("1001", "1002", "1003"):
                order = get_order(number)
                reply = write_reply(kind, order, get_late_policy(order["days_late"]))
                self.assertIn(number, reply)
                self.assertNotIn("{", reply)


class ErrorTests(unittest.TestCase):
    def test_order_system_down_gives_an_error_not_a_crash(self):
        with patch("order_helper.tools.ORDERS", BrokenOrders()):
            self.assertIn("not available", run_tool("get_order", {"order_id": "1001"})["error"])

    def test_offline_agent_takes_over_when_claude_fails(self):
        draft, _, problem = draft_reply(BrokenClaude(), "Where is order 1001?", show=False)
        self.assertIn("1001", draft)
        self.assertIn("cannot be reached", problem)

    def test_every_demo_case(self):
        for case in CASES:
            with self.subTest(case[0]):
                self.assertTrue(run_case(OfflineClient(), *case)["passed"])


if __name__ == "__main__":
    unittest.main()
