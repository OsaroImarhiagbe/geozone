import re
import time
from uuid import uuid4

import structlog
from starlette.datastructures import Headers, MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send
from structlog.contextvars import bind_contextvars, clear_contextvars

logger = structlog.get_logger(__name__)
_CID_RE = re.compile(r"^[A-Za-z0-9_\-]{8,64}$")


class LoggingMiddleware:
    def __init__(self, app: ASGIApp, *, exclude_paths: set[str] | None = None) -> None:
        self.app = app
        self.exclude_paths = exclude_paths or set()

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        headers = Headers(scope=scope)
        incoming = headers.get("x-correlation-id")
        correlation_id = incoming if incoming and _CID_RE.match(incoming) else str(uuid4())
        client = scope.get("client")
        path = scope["path"]

        clear_contextvars()
        bind_contextvars(
            correlation_id=correlation_id,
            method=scope["method"],
            path=path,
            client_ip=client[0] if client else None,
        )

        should_log = path not in self.exclude_paths
        start = time.perf_counter()
        status_code = 500

        async def send_wrapper(message: Message) -> None:
            nonlocal status_code
            if message["type"] == "http.response.start":
                status_code = message["status"]
                MutableHeaders(scope=message)["x-correlation-id"] = correlation_id
            await send(message)

        try:
            await self.app(scope, receive, send_wrapper)
        except Exception as exc:
            if should_log:
                logger.exception(
                    "http_request_failed",
                    status_code=500,
                    duration_ms=round((time.perf_counter() - start) * 1000, 2),
                    error_type=type(exc).__name__,
                )
            raise
        else:
            if should_log:
                logger.info(
                    "http_request_completed",
                    status_code=status_code,
                    duration_ms=round((time.perf_counter() - start) * 1000, 2),
                )
        finally:
            clear_contextvars()