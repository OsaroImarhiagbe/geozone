from contextvars import ContextVar
from typing import Any
from uuid import uuid4


# Thread-safe context storage
request_context: ContextVar[dict[str, Any]] = ContextVar("request_context")


def get_correlation_id() -> str:
    """Get the current correlation ID or generate a new one."""
    try:
        ctx = request_context.get()
        return ctx.get("correlation_id", str(uuid4()))
    except LookupError:
        return str(uuid4())


def set_correlation_id(correlation_id: str | None = None) -> str:
    """Set or generate a correlation ID for the current request."""
    cid = correlation_id or str(uuid4())
    try:
        ctx = request_context.get().copy()
    except LookupError:
        ctx = {}

    ctx["correlation_id"] = cid
    request_context.set(ctx)
    return cid


def bind_request_context(**kwargs: Any) -> None:
    """Bind additional context to the current request."""
    try:
        ctx = request_context.get().copy()
    except LookupError:
        ctx = {}

    ctx.update(kwargs)
    request_context.set(ctx)


def clear_request_context() -> None:
    """Clear the request context."""
    request_context.set({})