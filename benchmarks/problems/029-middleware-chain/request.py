"""Request and Response objects for the middleware chain."""

from __future__ import annotations


class Request:
    """Represents an incoming request with headers and body."""

    def __init__(self, path: str, method: str = "GET", headers: dict | None = None, body: str = ""):
        self.path = path
        self.method = method
        self.headers = headers or {}
        self.body = body
        self.context: dict = {}  # Middleware can attach data here

    def __repr__(self) -> str:
        return f"<Request {self.method} {self.path}>"


class Response:
    """Represents an outgoing response."""

    def __init__(self, status: int = 200, body: str = "", headers: dict | None = None):
        self.status = status
        self.body = body
        self.headers = headers or {}
        self.processing_log: list[str] = []  # Track middleware execution order

    def __repr__(self) -> str:
        return f"<Response {self.status}>"
