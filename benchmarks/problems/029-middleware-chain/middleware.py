"""Middleware chain: processes requests through a stack of handlers."""

from __future__ import annotations

from request import Request, Response


class MiddlewareChain:
    """Builds and executes a middleware pipeline.

    Middleware should execute in LIFO order (last added = outermost = runs first).
    Each middleware receives (request, next_handler) and can:
      - Modify the request before calling next_handler
      - Modify the response after calling next_handler
      - Short-circuit by returning a Response without calling next_handler
    """

    def __init__(self):
        self._handlers: list = []
        self._final_handler = None

    def use(self, handler) -> MiddlewareChain:
        """Add a middleware handler to the chain.

        Handlers are functions with signature:
            (request: Request, next_handler: Callable) -> Response
        """
        self._handlers.append(handler)
        return self

    def set_final_handler(self, handler) -> None:
        """Set the innermost handler that produces the base response."""
        self._final_handler = handler

    def execute(self, request: Request) -> Response:
        """Execute the middleware chain against a request.

        The chain should run in LIFO order: the last handler added via use()
        should be the first to process the request (outermost layer).
        """
        if self._final_handler is None:
            raise RuntimeError("No final handler set")

        def build_chain(handlers, final):
            """Build nested handler calls from the handler list."""
            if not handlers:
                return final

            current = handlers[0]
            rest = handlers[1:]
            inner = build_chain(rest, final)
            return lambda req: current(req, inner)

        chain = build_chain(self._handlers, self._final_handler)
        return chain(request)
