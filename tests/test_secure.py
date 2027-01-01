"""Tests for the database, the security gate and the review desk."""
import json
import os
import sqlite3
import tempfile
import threading
import unittest
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, HTTPServer
from importlib.util import find_spec
from pathlib import Path
from unittest.mock import patch

from order_helper import db, gate

# Fake personal data. None of it may ever leave the company.
PERSONAL = ["Zara Khan", "9123456789", "+91 98765-43210", "zara.khan@example.com",
            "zara@okbank", "2345 6789 0123", "ABCDE1234F", "4111 1111 1111 1111",
            "44 Rose Road, Pune", "739182", "sk-test-abcdefghijklmnop1234",
            "९१२३४५६७८९", "91\u200b23456789", "9 1 2 3 4 5 6 7 8 9",
            "(912) 345-6789", "9123.456.789", "2345.6789.0123", "ABCDE 1234 F",
            "zara (at) example.com", "flat 7B, Sai Krupa", "nine one two three four five"]
MESSAGE = ("My name is Zara Khan. Phone 9123456789 or +91 98765-43210, mail "
           "zara.khan@example.com, UPI zara@okbank. My address is 44 Rose Road, Pune. "
           "I want a refund for order 1002")


class GateTests(unittest.TestCase):
    def test_personal_data_is_masked(self):
        masked, tokens = gate.mask(MESSAGE)
        for value in ("Zara", "9123456789", "43210", "@", "Rose Road", "1002"):
            self.assertNotIn(value, masked)
        self.assertEqual(gate.leaks(masked), [])
        self.assertEqual(gate.unmask(masked, tokens), MESSAGE)

    def test_phone_number_is_not_mistaken_for_the_order(self):
        masked, tokens = gate.mask("Call +91 98765-43210 about order 1002")
        self.assertEqual(tokens[gate.order_token(masked, tokens)], "1002")

    def test_nothing_personal_passes_both_checks(self):
        for value in PERSONAL[1:]:  # a name alone needs the records or "I am"
            with self.subTest(value):
                text = f"please check {value} thanks"
                masked, _ = gate.mask(text)
                blocked = gate.blockers(text) or gate.leaks(masked)
                self.assertTrue(blocked or gate.normal(value) not in masked, masked)
                if not blocked:
                    self.assertNotRegex(gate.TOKEN.sub("", masked), r"\d{3}")

    def test_blocked_and_removed_data(self):
        self.assertEqual(gate.blockers("Aadhaar 2345 6789 0123"), ["Aadhaar number"])
        self.assertEqual(gate.blockers("PAN abcde1234f"), ["PAN"])
        self.assertNotIn("4111", gate.scrub("card 4111 1111 1111 1111"))
        self.assertNotIn("739182", gate.scrub("my OTP is 739182"))
        self.assertNotIn("hunter22", gate.scrub("password: hunter22"))


@unittest.skipUnless(find_spec("cryptography"), "needs requirements-secure.txt")
class DeskTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        root = Path(self.folder.name)
        for patcher in (patch.dict(os.environ, {"ORDER_DB": str(root / "shop.db")}),
                        patch("order_helper.agent.APPROVED_FILE", root / "approved.txt")):
            patcher.start()
            self.addCleanup(patcher.stop)
        from order_helper import llm, pipeline, users
        self.pipeline, self.users, self.llm = pipeline, users, llm
        pipeline.setup()

    def run_with_llm(self, text, answer=lambda prompt: "A team member will reply."):
        prompts = []

        def fake(prompt):
            prompts.append(prompt)
            return answer(prompt)

        with patch.dict(self.llm.BRAINS, {"claude": fake}):
            one = self.pipeline.view(self.pipeline.process(text, brain="claude"))
        return one, prompts

    def test_llm_gets_masked_text_only(self):
        one, prompts = self.run_with_llm(MESSAGE, lambda p: "Noted for ORDER_1, NAME_1.")
        self.assertEqual(len(prompts), 1)
        for value in ("Zara", "9123456789", "43210", "example.com", "Rose Road", "1002"):
            self.assertNotIn(value, prompts[0])
        self.assertEqual(one["written_by"], "claude LLM")
        self.assertNotIn("Zara", one["reply_masked"])

    def test_known_customer_name_is_masked_without_any_hint(self):
        _, prompts = self.run_with_llm("refund for order 1002 please, Ravi")
        self.assertNotIn("Ravi", prompts[0])

    def test_aadhaar_is_never_sent(self):
        one, prompts = self.run_with_llm("refund order 1002, Aadhaar 2345 6789 0123")
        self.assertEqual((prompts, one["status"]), ([], "blocked"))

    def test_last_check_blocks_when_masking_fails(self):
        with patch("order_helper.gate.mask", lambda text, known=(), **_: (text, {})):
            one, prompts = self.run_with_llm("refund order 1002, call 9123456789")
        self.assertEqual((prompts, one["status"]), ([], "blocked"))

    def test_simple_questions_never_reach_the_llm(self):
        one, prompts = self.run_with_llm("Where is order 1002?")
        self.assertEqual(prompts, [])
        self.assertEqual(one["would_auto"], 1)

    def test_offline_takes_over_when_the_llm_fails(self):
        def broken(prompt):
            raise ConnectionError

        one, _ = self.run_with_llm("I want a refund for order 1002", broken)
        self.assertEqual(one["written_by"], "offline model")

    def test_a_made_up_offer_from_the_llm_is_warned(self):
        one, _ = self.run_with_llm("I want a refund for order 1002",
                                   lambda p: "You get a discount.")
        self.assertTrue(one["warnings"])
        self.assertEqual(one["would_auto"], 0)

    def test_database_holds_no_readable_personal_data_outside_masked_columns(self):
        self.pipeline.process(MESSAGE, brain="offline")
        raw = db.path().read_bytes()
        for value in (b"Zara", b"9123456789", b"zara.khan", b"Rose Road",
                      b"Ravi Kumar", b"ravi@example.com"):
            self.assertNotIn(value, raw)

    def test_only_a_supervisor_sees_real_values_and_it_is_recorded(self):
        number = self.pipeline.process(MESSAGE, brain="offline")
        with self.assertRaises(PermissionError):
            self.pipeline.reveal(number, "agent", "agent")
        self.assertIn("Zara", self.pipeline.reveal(number, "boss", "supervisor")["original"])
        events = [row["event"] for row in self.pipeline.dashboard()["log"]]
        self.assertIn("reveal refused", events)
        self.assertIn("real data viewed", events)

    def test_decision_once_and_cannot_be_changed(self):
        number = self.pipeline.process("Where is order 1001?", brain="offline")
        self.pipeline.decide(number, "approved", "agent")
        with self.assertRaises(ValueError):
            self.pipeline.decide(number, "rejected", "agent")
        for sql in ("DELETE FROM decisions", "UPDATE decisions SET who='x'",
                    "DELETE FROM audit_log"):
            with self.assertRaises(sqlite3.IntegrityError), db.connect() as connection:
                connection.execute(sql)
        with db.connect() as connection:
            self.assertEqual(connection.execute("SELECT count(*) FROM mask_tokens").fetchone()[0], 0)

    def test_old_personal_text_is_deleted(self):
        number = self.pipeline.process(MESSAGE, brain="offline")
        self.assertEqual(self.pipeline.purge(0), 0)  # still open, so it is kept
        self.pipeline.decide(number, "rejected", "agent")
        self.assertEqual(self.pipeline.purge(0), 1)
        self.assertEqual(self.pipeline.reveal(number, "boss", "supervisor")["original"], "(deleted)")

    def test_intake_backup_and_restore(self):
        import desk
        with patch.dict(os.environ, {"ORDER_BRAIN": "offline"}):
            self.assertEqual(desk.intake(desk.SAMPLE), (7, 0))
        saved = desk.backup(Path(self.folder.name) / "backups")
        self.assertNotIn(b"CREATE TABLE", saved.read_bytes())
        db.path().unlink()
        desk.restore(saved)
        self.assertEqual(self.pipeline.dashboard()["total"], 7)

    def test_local_llm_is_called_on_this_computer(self):
        class Fake(BaseHTTPRequestHandler):
            def do_POST(self):
                self.rfile.read(int(self.headers["Content-Length"]))
                body = json.dumps({"message": {"content": "hello"}}).encode()
                self.send_response(200)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *_):
                pass

        server = HTTPServer(("127.0.0.1", 0), Fake)
        threading.Thread(target=server.handle_request, daemon=True).start()
        self.addCleanup(server.server_close)
        with patch.dict(os.environ, {"OLLAMA_URL": f"http://127.0.0.1:{server.server_port}"}):
            self.assertEqual(self.llm.ask_local("hi"), "hello")

    def start_server(self):
        from order_helper.server import make_server
        server = make_server()
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return server.server_port

    def post(self, port, path, data, cookie="", **headers):
        connection = HTTPConnection("127.0.0.1", port, timeout=5)
        connection.request("POST", path, json.dumps(data),
                           {"Content-Type": "application/json", "Cookie": cookie, **headers})
        answer = connection.getresponse()
        answer.read()
        result = answer.status, (answer.getheader("Set-Cookie") or "").split(";")[0]
        connection.close()
        return result

    def test_desk_needs_a_login_and_locks_after_wrong_passwords(self):
        self.users.add("agent", "agent", "correct-horse-1")
        port = self.start_server()
        self.assertEqual(self.post(port, "/dashboard", {})[0], 401)
        status, cookie = self.post(port, "/login", {"name": "agent", "password": "correct-horse-1"})
        self.assertEqual(status, 200)
        self.assertEqual(self.post(port, "/dashboard", {}, cookie)[0], 200)
        self.assertEqual(self.post(port, "/reveal", {"id": 1}, cookie)[0], 403)
        self.assertEqual(self.post(port, "/dashboard", {}, cookie, Host="evil.example")[0], 403)
        self.assertEqual(self.post(port, "/new", {}, cookie, **{"Content-Length": "-1"})[0], 400)
        wrong = {"name": "agent", "password": "no"}
        self.assertEqual([self.post(port, "/login", wrong)[0] for _ in range(6)][-1], 429)


if __name__ == "__main__":
    unittest.main()
