"""The review desk: login, queue, dashboard and data view."""
import json
import os
import secrets
import time
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import pipeline, users

PAGE = Path(__file__).resolve().parent / "desk_page.html"
SESSION_SECONDS = 8 * 60 * 60
MAX_TRIES, LOCK_SECONDS = 5, 300


class Handler(BaseHTTPRequestHandler):
    timeout = 30  # a slow or broken request cannot hold the server

    def do_GET(self):
        if not self._is_allowed_host():
            return self._send(403, {"error": "Not allowed"})
        if self.path == "/health":
            return self._send(200, {"status": "ok"})
        if self.path == "/":
            return self._send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
        self._send(404, {"error": "Page not found"})

    def do_POST(self):
        # JSON only: this stops other websites from sending forms to our page.
        if not self._is_allowed_host() or self.headers.get("Content-Type") != "application/json":
            return self._send(403, {"error": "Not allowed"})
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 <= size <= 20_000:
                raise ValueError("Bad request size")
            data = json.loads(self.rfile.read(size))
            if self.path == "/login":
                return self._login(data)
            user = self._user()
            if user is None:
                return self._send(401, {"error": "Please sign in"})
            self._send(200, self._action(data, *user))
        except PermissionError as error:
            self._send(403, {"error": str(error)})
        except (KeyError, TypeError, ValueError, AttributeError) as error:
            self._send(400, {"error": str(error).strip("'\"") or "Bad request"})

    def _action(self, data, name, role):
        if self.path == "/new":
            return pipeline.view(pipeline.process(data["text"], who=name))
        if self.path == "/view":
            return pipeline.view(int(data["id"]))
        if self.path == "/decide":
            pipeline.decide(int(data["id"]), data["decision"], name)
            return pipeline.view(int(data["id"]))
        if self.path == "/reveal":
            return pipeline.reveal(int(data["id"]), name, role)
        if self.path == "/dashboard":
            return {**pipeline.dashboard(), "user": name, "role": role}
        if self.path == "/logout":
            self.server.sessions.pop(self._token(), None)
            return {"message": "Signed out"}
        raise ValueError("Unknown action")

    def _login(self, data):
        name, password = str(data["name"]), str(data["password"])
        tries, until = self.server.failed.get(name, (0, 0))
        if tries >= MAX_TRIES and time.time() < until:
            return self._send(429, {"error": "Too many tries. Wait 5 minutes."})
        role = users.check(name, password)
        if role is None:
            self.server.failed[name] = (tries + 1, time.time() + LOCK_SECONDS)
            return self._send(401, {"error": "Wrong name or password"})
        self.server.failed.pop(name, None)
        token = secrets.token_urlsafe(32)
        self.server.sessions[token] = (name, role, time.time() + SESSION_SECONDS)
        self._send(200, {"user": name, "role": role}, cookie=token)

    def _token(self):
        cookie = SimpleCookie(self.headers.get("Cookie", ""))
        return cookie["session"].value if "session" in cookie else ""

    def _user(self):
        name, role, until = self.server.sessions.get(self._token(), ("", "", 0))
        return (name, role) if time.time() < until else None

    def _is_allowed_host(self):
        port = os.environ.get("DESK_PUBLIC_PORT", str(self.server.server_port))
        return self.headers.get("Host") in (f"127.0.0.1:{port}", f"localhost:{port}")

    def _send(self, status, body, kind="application/json", cookie=None):
        if not isinstance(body, bytes):
            body = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy",
                         "default-src 'none'; style-src 'unsafe-inline'; "
                         "script-src 'unsafe-inline'; connect-src 'self'; img-src data:")
        if cookie:
            self.send_header("Set-Cookie", f"session={cookie}; HttpOnly; SameSite=Strict; Path=/")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_):
        """Stay quiet, so customer text is never printed."""


def make_server(port=0):
    """DESK_HOST is changed only inside Docker, where the port stays on this computer."""
    pipeline.setup()
    server = ThreadingHTTPServer((os.environ.get("DESK_HOST", "127.0.0.1"), port), Handler)
    server.sessions, server.failed = {}, {}
    return server
