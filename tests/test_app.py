"""Run: python -m unittest"""
import json
import subprocess
import sys
import tempfile
import csv
import threading
import unittest
from http.client import HTTPConnection
from pathlib import Path
from unittest.mock import patch

import check_limits
from order_helper import checks
from order_helper.agent import draft_reply, run_agent
from order_helper.demo import CASES, BrokenClaude, BrokenOrders, run_case
from order_helper.offline import model
from order_helper.offline.client import OfflineClient, write_reply
from order_helper.skills import SKILLS, load_skill
from order_helper.tools import get_late_policy, get_order, run_tool
from order_helper.web import make_server

PROJECT = Path(__file__).resolve().parent.parent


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


class ClaudeCodeTests(unittest.TestCase):
    """The hooks and settings in .claude/"""

    def guard(self, **tool_input):
        hook = PROJECT / ".claude" / "hooks" / "guard.py"
        return subprocess.run([sys.executable, str(hook)], text=True, capture_output=True,
                              input=json.dumps({"tool_input": tool_input})).returncode

    def test_guard_blocks_dangerous_actions(self):
        fake_key = "sk-ant-" + "x" * 30
        for tool_input in (
            {"file_path": "app.py", "content": f"key = '{fake_key}'"},
            {"file_path": "C:\\work\\AI\\.env", "content": "A=1"},
            {"file_path": "order_helper/offline/model.json", "content": "{}"},
            {"command": "rm -rf doc"},
            {"command": "git push origin main --force"},
            {"command": "git add my_examples.csv"},
        ):
            with self.subTest(tool_input):
                self.assertEqual(self.guard(**tool_input), 2)

    def test_guard_allows_normal_work(self):
        for tool_input in (
            {"file_path": "order_helper/tools.py", "content": "x = 1"},
            {"command": "python -m unittest"},
            {"command": "git push origin offline-agent"},
        ):
            with self.subTest(tool_input):
                self.assertEqual(self.guard(**tool_input), 0)

    def test_settings_point_to_real_hooks(self):
        settings = json.loads((PROJECT / ".claude" / "settings.json").read_text(encoding="utf-8"))
        for groups in settings["hooks"].values():
            for hook in groups[0]["hooks"]:
                path = hook["args"][0].replace("${CLAUDE_PROJECT_DIR}", str(PROJECT))
                self.assertTrue(Path(path).exists(), path)

    def test_every_skill_and_agent_has_a_name_and_description(self):
        files = [*PROJECT.glob(".claude/skills/*/SKILL.md"), *PROJECT.glob(".claude/agents/*.md")]
        self.assertEqual(len(files), 6)
        for file in files:
            details = file.read_text(encoding="utf-8").split("---")[1]
            self.assertIn("name: ", details)
            self.assertIn("description: ", details)


class WebServerTests(unittest.TestCase):
    """The browser tests are in e2e/. These need no browser."""

    def setUp(self):
        self.server = make_server()
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def post(self, path, data, **headers):
        connection = HTTPConnection("127.0.0.1", self.server.server_port, timeout=5)
        connection.request("POST", path, json.dumps(data),
                           {"Content-Type": "application/json", **headers})
        answer = connection.getresponse()
        result = answer.status, json.loads(answer.read())
        connection.close()
        return result

    def test_only_this_computer_can_connect(self):
        self.assertEqual(self.server.server_address[0], "127.0.0.1")
        self.assertEqual(self.post("/ask", {"question": "hi"}, Host="evil.example")[0], 403)

    def test_forms_from_other_websites_are_refused(self):
        headers = {"Content-Type": "text/plain"}
        self.assertEqual(self.post("/ask", {"question": "hi"}, **headers)[0], 403)

    def test_page_cannot_change_the_draft_or_approve_twice(self):
        ticket = self.post("/ask", {"question": "Where is order 1001?"})[1]["ticket"]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "approved.txt"
            with patch("order_helper.agent.APPROVED_FILE", path):
                data = {"ticket": ticket, "draft": "changed"}
                self.assertEqual(self.post("/approve", data)[0], 200)
                self.assertEqual(self.post("/approve", data)[0], 400)
            saved = path.read_text(encoding="utf-8")
        self.assertIn("1001", saved)
        self.assertNotIn("changed", saved)

    def test_bad_questions_give_a_clear_error(self):
        for data in ({"question": "  "}, {"question": "x" * 1001}, {"question": 5}, {}, []):
            with self.subTest(str(data)[:30]):
                self.assertEqual(self.post("/ask", data)[0], 400)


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


class LimitCheckTests(unittest.TestCase):
    def limits(self, question, draft):
        return {one["property"] for one in checks.check_draft(question, draft)}

    def test_every_limit_case(self):
        with open(check_limits.CASES, encoding="utf-8", newline="") as file:
            for case in csv.DictReader(file):
                with self.subTest(case["title"]):
                    self.assertTrue(check_limits.run_case(case)["passed"])

    def test_facts_from_tools_give_no_warning(self):
        order = checks.get_order("1002")
        draft = f"Order 1002 was due on {order['due_date']}. We can offer free delivery."
        self.assertEqual(self.limits("Where is order 1002?", draft), set())

    def test_offer_without_a_late_order_is_flagged(self):
        self.assertIn(checks.PREDICTION,
                      self.limits("Where is order 1001?", "You get free delivery."))


if __name__ == "__main__":
    unittest.main()
