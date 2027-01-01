"""A small web server for our offline agent. It uses only Python's own library."""
import json
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .agent import draft_reply, save_reply
from .checks import check_reply
from .demo import describe
from .offline import model
from .offline.client import OfflineClient

PAGE = Path(__file__).resolve().parent / "web_page.html"
MAX_QUESTION = 1000


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if not self._is_local():
            self._send(403, {"error": "Only this computer can use this page"})
        elif self.path == "/":
            self._send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
        else:
            self._send(404, {"error": "Page not found"})

    def do_POST(self):
        # JSON only: this stops other websites from sending forms to our page.
        if not self._is_local() or self.headers.get("Content-Type") != "application/json":
            return self._send(403, {"error": "Not allowed"})
        actions = {"/ask": self._ask, "/approve": self._approve,
                   "/reject": self._reject, "/teach": self._teach}
        if self.path not in actions:
            return self._send(404, {"error": "Page not found"})
        try:
            size = min(int(self.headers.get("Content-Length", 0)), 20_000)
            data = json.loads(self.rfile.read(size))
            self._send(200, actions[self.path](data))
        except (KeyError, TypeError, ValueError, AttributeError) as error:
            self._send(400, {"error": str(error).strip("'\"") or "Bad request"})

    def _ask(self, data):
        question = data["question"].strip()
        if not question:
            raise ValueError("Please type a question")
        if len(question) > MAX_QUESTION:
            raise ValueError(f"Please use fewer than {MAX_QUESTION} letters")
        kind, sure = model.classify(question)
        steps = []
        draft, _, _ = draft_reply(OfflineClient(), question, show=False, steps=steps)
        ticket = uuid.uuid4().hex
        # The server keeps the draft, so the page cannot change what is saved.
        self.server.drafts[ticket] = {"question": question, "draft": draft}
        return {"ticket": ticket, "kind": model.KINDS[kind], "sure": round(sure * 100),
                "draft": draft,
                "warnings": check_reply(question, draft, steps),
                "steps": [{"tool": f"{name}({', '.join(map(str, used.values()))})",
                           "result": describe(result), "error": "error" in result}
                          for name, used, result in steps]}

    def _approve(self, data):
        save_reply(self._take(data["ticket"], "drafts")["draft"])
        return {"message": "Approved and saved. No email was sent."}

    def _reject(self, data):
        self.server.rejected[data["ticket"]] = self._take(data["ticket"], "drafts")
        return {"message": "Rejected. No reply was saved.", "kinds": model.KINDS}

    def _teach(self, data):
        if data["kind"] not in model.KINDS:
            raise ValueError("Unknown kind")
        question = self._take(data["ticket"], "rejected")["question"]
        model.add_example(question, data["kind"])
        return {"message": "Saved. Run python train.py to teach our agent."}

    def _take(self, ticket, store):
        try:
            return getattr(self.server, store).pop(ticket)
        except KeyError:
            raise ValueError("This draft was already handled") from None

    def _is_local(self):
        port = self.server.server_port
        return self.headers.get("Host") in (f"127.0.0.1:{port}", f"localhost:{port}")

    def _send(self, status, body, kind="application/json"):
        if not isinstance(body, bytes):
            body = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Content-Security-Policy",
                         "default-src 'none'; style-src 'unsafe-inline'; "
                         "script-src 'unsafe-inline'; connect-src 'self'; img-src data:")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_):
        """Stay quiet, so customer questions are not printed."""


def make_server(port=0):
    """Port 0 picks any free port. Only this computer can connect."""
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.drafts, server.rejected = {}, {}
    return server
