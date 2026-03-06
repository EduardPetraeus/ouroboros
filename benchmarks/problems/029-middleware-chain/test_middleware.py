from middleware import MiddlewareChain
from request import Request, Response


def _make_logging_middleware(label: str):
    """Create a middleware that logs its label to the response processing_log."""

    def handler(request: Request, next_handler) -> Response:
        request.context.setdefault("order", []).append(f"{label}:before")
        response = next_handler(request)
        response.processing_log.append(f"{label}:after")
        return response

    return handler


def _final_handler(request: Request) -> Response:
    """The innermost handler that produces a base response."""
    resp = Response(status=200, body="OK")
    resp.processing_log.append("final")
    return resp


def test_lifo_execution_order():
    """Last-added middleware should execute first (outermost layer)."""
    chain = MiddlewareChain()
    chain.use(_make_logging_middleware("first"))
    chain.use(_make_logging_middleware("second"))
    chain.use(_make_logging_middleware("third"))
    chain.set_final_handler(_final_handler)

    request = Request("/test")
    response = chain.execute(request)

    # LIFO: third runs first (outermost), then second, then first, then final
    assert request.context["order"] == ["third:before", "second:before", "first:before"]
    assert response.processing_log == ["final", "first:after", "second:after", "third:after"]


def test_single_middleware():
    """A single middleware should wrap the final handler."""
    chain = MiddlewareChain()
    chain.use(_make_logging_middleware("only"))
    chain.set_final_handler(_final_handler)

    request = Request("/test")
    response = chain.execute(request)

    assert request.context["order"] == ["only:before"]
    assert response.processing_log == ["final", "only:after"]


def test_short_circuit_middleware():
    """A middleware can short-circuit by not calling next_handler."""

    def auth_middleware(request: Request, next_handler) -> Response:
        if "Authorization" not in request.headers:
            return Response(status=401, body="Unauthorized")
        return next_handler(request)

    chain = MiddlewareChain()
    chain.use(_make_logging_middleware("logging"))
    chain.use(auth_middleware)  # Added last, should run first (LIFO)
    chain.set_final_handler(_final_handler)

    # No auth header -> auth middleware should short-circuit before logging runs
    request = Request("/secure")
    response = chain.execute(request)

    assert response.status == 401
    assert "order" not in request.context  # Logging middleware never ran


def test_no_final_handler_raises():
    """Executing without a final handler should raise RuntimeError."""
    chain = MiddlewareChain()
    chain.use(_make_logging_middleware("test"))

    import pytest

    with pytest.raises(RuntimeError, match="No final handler"):
        chain.execute(Request("/test"))


def test_middleware_modifies_request():
    """Outer middleware can modify the request before inner middleware sees it."""

    def add_header(request: Request, next_handler) -> Response:
        request.headers["X-Added"] = "yes"
        return next_handler(request)

    def check_header(request: Request, next_handler) -> Response:
        # This middleware is added first, so in LIFO it runs second (inner)
        assert request.headers.get("X-Added") == "yes"
        return next_handler(request)

    chain = MiddlewareChain()
    chain.use(check_header)  # Added first -> inner in LIFO
    chain.use(add_header)  # Added last -> outer in LIFO, runs first
    chain.set_final_handler(_final_handler)

    request = Request("/test")
    response = chain.execute(request)
    assert response.status == 200
