"""Small HTTP API for the local engine, using only the standard library.

It listens on this computer only and keeps no texts. Requests from web pages on other
origins are refused, because any site open in the browser could otherwise reach it.
"""

from __future__ import annotations

import json
import os
import socket
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock
from urllib.parse import urlsplit

from .engine import Engine
from .spelling import check_all

MAX_BYTES = 200_000
MAX_WORDS = 5_000
LOOPBACK = {"127.0.0.1", "localhost", "::1"}


class RequestError(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status


def _text(body: dict, name: str) -> str:
    value = body.get(name)
    if not isinstance(value, str) or not value.strip():
        raise RequestError(422, f"{name} must be non-empty text")
    if len(value.split()) > MAX_WORDS:
        raise RequestError(413, f"{name} is limited to {MAX_WORDS} words")
    return value


def _language(body: dict) -> str | None:
    value = body.get("language")
    if value not in (None, "pt-BR", "en"):
        raise RequestError(422, "language must be pt-BR or en")
    return value


def _host(address: str) -> str | None:
    try:
        return urlsplit(address).hostname
    except ValueError:
        return None


class Server(ThreadingHTTPServer):
    # On Windows this option lets two programs share a port, and texts could reach the other one.
    allow_reuse_address = os.name != "nt"

    def server_bind(self) -> None:
        if os.name == "nt":
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def make_server(engine: Engine | None, port: int = 8765) -> ThreadingHTTPServer:
    busy = Lock()

    class Handler(BaseHTTPRequestHandler):
        server_version = "aucternis"
        sys_version = ""
        timeout = 30

        def log_message(self, *args) -> None:
            """Texts and addresses are never logged."""

        def reply(self, status: int, payload: dict) -> None:
            data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(data)

        def trusted(self) -> None:
            host = self.headers.get("Host", "").lower()
            if _host(f"//{host}") not in LOOPBACK:
                raise RequestError(403, "unexpected host")
            origin = self.headers.get("Origin")
            if origin is not None and origin.lower() != f"http://{host}":
                raise RequestError(403, "unexpected origin")

        def body(self) -> dict:
            if self.headers.get_content_type() != "application/json":
                raise RequestError(415, "send application/json")
            try:
                size = int(self.headers.get("Content-Length", ""))
            except ValueError:
                raise RequestError(411, "content length required") from None
            if not 0 < size <= MAX_BYTES:
                raise RequestError(413, "request too large or empty")
            try:
                self.consumed = True
                value = json.loads(self.rfile.read(size))
            except ValueError:
                raise RequestError(400, "invalid JSON") from None
            if not isinstance(value, dict):
                raise RequestError(400, "send a JSON object")
            return value

        def do_GET(self) -> None:
            self.run(self.get)

        def do_POST(self) -> None:
            self.run(self.post)

        def drain(self) -> None:
            """Read what a refused client is still sending so that it can see the answer."""
            if self.command != "POST" or self.consumed or self.headers.get("Expect"):
                return
            size = self.headers.get("Content-Length", "")
            known = size.isascii() and size.isdigit()
            left = min(int(size), 10 * MAX_BYTES) if known else 10 * MAX_BYTES
            until = time.monotonic() + 3
            try:
                # Without a usable length, a short silence is the only sign of the end.
                self.connection.settimeout(3 if known else 0.2)
                while left > 0 and time.monotonic() < until:
                    if not (chunk := self.rfile.read1(min(left, 65536))):
                        break
                    left -= len(chunk)
            except OSError:
                pass

        def run(self, action) -> None:
            self.consumed = False
            try:
                self.trusted()
                self.reply(200, action())
            except RequestError as error:
                self.drain()
                self.close_connection = True
                self.reply(error.status, {"error": str(error)})
            except ConnectionError as error:
                self.reply(503, {"error": str(error)})
            except ValueError as error:
                self.reply(502, {"error": str(error)})

        def get(self) -> dict:
            if self.path == "/health":
                return {"status": "ok", "rewriting": engine is not None}
            raise RequestError(404, "not found")

        def post(self) -> dict:
            if self.path == "/v1/guard":
                body = self.body()
                draft, output = _text(body, "draft"), _text(body, "output")
                return check_all(draft, output, _language(body)).as_dict()
            if self.path == "/v1/rewrite":
                body = self.body()
                text, language = _text(body, "text"), _language(body)
                if engine is None:
                    raise RequestError(503, "no model server configured")
                if not busy.acquire(blocking=False):
                    raise RequestError(429, "another rewrite is running")
                try:
                    return engine.rewrite(text, language).as_dict()
                finally:
                    busy.release()
            raise RequestError(404, "not found")

    return Server(("127.0.0.1", port), Handler)
