"""Request body limits enforced before FastAPI parses multipart form data."""

from collections.abc import Callable
import asyncio
import time


class RequestBodyLimitMiddleware:
    def __init__(
        self, app: Callable, *, max_bytes: int, limited_path_prefixes: tuple[str, ...],
        max_concurrent_uploads: int = 3, receive_timeout_seconds: float = 30,
        total_timeout_seconds: float = 300,
    ):
        self.app = app
        self.max_bytes = max_bytes
        self.limited_path_prefixes = limited_path_prefixes
        self.max_concurrent_uploads = max_concurrent_uploads
        self.receive_timeout_seconds = receive_timeout_seconds
        self.total_timeout_seconds = total_timeout_seconds
        self._upload_slots = asyncio.Semaphore(max_concurrent_uploads)

    async def __call__(self, scope, receive, send):
        path = scope.get("path", "")
        is_upload = (
            scope.get("method") == "POST"
            and any(
                path.startswith(prefix)
                and path[len(prefix):].count("/") == 2
                and path.endswith(("/sources/upload-csv", "/sources/upload-pdf", "/sources/upload-txt", "/sources/upload-xlsx", "/sources/upload-json", "/sources/upload-docx", "/sources/upload-image"))
                for prefix in self.limited_path_prefixes
            )
        )
        if scope["type"] != "http" or not is_upload:
            await self.app(scope, receive, send)
            return

        try:
            await asyncio.wait_for(self._upload_slots.acquire(), timeout=0.1)
        except asyncio.TimeoutError:
            await self._reject(scope, receive, send, status_code=429, code="UPLOAD_CAPACITY_EXCEEDED")
            return

        headers = {key.lower(): value for key, value in scope.get("headers", [])}
        raw_length = headers.get(b"content-length")
        if raw_length is not None:
            try:
                content_length = int(raw_length)
            except ValueError:
                content_length = -1
            if content_length < 0 or content_length > self.max_bytes:
                self._upload_slots.release()
                await self._reject(scope, receive, send)
                return

        received = 0
        started = time.monotonic()

        async def limited_receive():
            nonlocal received
            remaining = self.total_timeout_seconds - (time.monotonic() - started)
            if remaining <= 0:
                raise RequestBodyTimeout
            try:
                message = await asyncio.wait_for(
                    receive(), timeout=min(self.receive_timeout_seconds, remaining)
                )
            except asyncio.TimeoutError as exc:
                raise RequestBodyTimeout from exc
            if message["type"] == "http.request":
                received += len(message.get("body", b""))
                if received > self.max_bytes:
                    raise RequestBodyTooLarge
            return message

        try:
            await asyncio.wait_for(
                self.app(scope, limited_receive, send), timeout=self.total_timeout_seconds
            )
        except RequestBodyTooLarge:
            # Parsing may already have begun for chunked requests; the cap still
            # bounds bytes delivered to the application, while proxies should
            # enforce the same limit at the network edge.
            await self._reject(scope, receive, send)
        except (RequestBodyTimeout, asyncio.TimeoutError):
            await self._reject(scope, receive, send, status_code=408, code="UPLOAD_TIMEOUT")
        finally:
            self._upload_slots.release()

    async def _reject(self, scope, receive, send, *, status_code: int = 413, code: str = "REQUEST_TOO_LARGE"):
        from starlette.responses import JSONResponse

        response = JSONResponse(
            status_code=status_code,
            content={"detail": {"code": code, "message": "Upload request was rejected by request limits."}},
        )
        await response(scope, receive, send)


class RequestBodyTooLarge(Exception):
    pass


class RequestBodyTimeout(Exception):
    pass
