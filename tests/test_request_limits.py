import asyncio

from backend.core.request_limits import RequestBodyLimitMiddleware


def run_middleware(headers, chunks, *, path="/api/v1/projects/p/sources/upload-csv", method="POST"):
    events = []
    parse_started = False

    async def downstream(scope, receive, send):
        nonlocal parse_started
        parse_started = True  # Represents the point multipart parsing would begin.
        while True:
            message = await receive()
            if not message.get("more_body"):
                break
        await send({"type": "http.response.start", "status": 200, "headers": []})
        await send({"type": "http.response.body", "body": b"ok"})

    async def receive():
        return chunks.pop(0) if chunks else {"type": "http.request", "body": b"", "more_body": False}

    async def send(message):
        events.append(message)

    middleware = RequestBodyLimitMiddleware(
        downstream, max_bytes=10, limited_path_prefixes=("/api/v1/projects/",)
    )
    scope = {
        "type": "http", "path": path,
        "method": method, "headers": headers,
    }
    asyncio.run(middleware(scope, receive, send))
    return events, parse_started


def test_rejects_oversized_content_length_before_multipart_parser():
    events, parse_started = run_middleware(
        [(b"content-length", b"11")],
        [{"type": "http.request", "body": b"ignored", "more_body": False}],
    )
    assert events[0]["status"] == 413
    assert parse_started is False


def test_rejects_understated_streamed_body_at_limit():
    events, parse_started = run_middleware(
        [(b"content-length", b"2")],
        [
            {"type": "http.request", "body": b"123456", "more_body": True},
            {"type": "http.request", "body": b"78901", "more_body": False},
        ],
    )
    assert events[0]["status"] == 413
    assert parse_started is True  # Stream limit aborts before excess bytes reach downstream.


def test_limits_apply_to_supported_upload_posts_only():
    for path in (
        "/api/v1/projects/p/sources/upload-csv",
        "/api/v1/projects/p/sources/upload-pdf",
        "/api/v1/projects/p/sources/upload-json",
        "/api/v1/projects/p/sources/upload-docx",
        "/api/v1/projects/p/sources/upload-image",
    ):
        events, _ = run_middleware(
            [(b"content-length", b"11")], [], path=path, method="POST"
        )
        assert events[0]["status"] == 413


def test_other_project_routes_and_methods_are_unaffected():
    unaffected = (
        ("/api/v1/projects/p/sources", "POST"),
        ("/api/v1/projects/p/sources/upload-csv/extra", "POST"),
        ("/api/v1/projects/p/sources/upload-pdf", "GET"),
        ("/api/v1/projects/p/sources/upload-csv", "PUT"),
    )
    for path, method in unaffected:
        events, parse_started = run_middleware(
            [(b"content-length", b"11")], [], path=path, method=method
        )
        assert events[0]["status"] == 200
        assert parse_started is True


def test_accepts_body_at_configured_limit():
    events, parse_started = run_middleware(
        [(b"content-length", b"10")],
        [{"type": "http.request", "body": b"1234567890", "more_body": False}],
    )
    assert events[0]["status"] == 200
    assert parse_started is True


def test_upload_receive_timeout_returns_safe_408():
    events = []
    async def downstream(scope, receive, send):
        await receive()
    async def receive():
        await asyncio.sleep(0.03)
        return {"type": "http.request", "body": b"", "more_body": False}
    async def send(message):
        events.append(message)
    middleware = RequestBodyLimitMiddleware(
        downstream, max_bytes=10, limited_path_prefixes=("/api/v1/projects/",),
        receive_timeout_seconds=0.005, total_timeout_seconds=1,
    )
    asyncio.run(middleware(
        {"type":"http","method":"POST","path":"/api/v1/projects/p/sources/upload-csv","headers":[]},
        receive, send,
    ))
    assert events[0]["status"] == 408
    assert b"UPLOAD_TIMEOUT" in events[1]["body"]


def test_declared_oversize_does_not_consume_upload_slot():
    events = []
    async def downstream(scope, receive, send):
        await send({"type":"http.response.start","status":200,"headers":[]})
        await send({"type":"http.response.body","body":b"ok"})
    async def receive():
        return {"type":"http.request","body":b"","more_body":False}
    async def send(message): events.append(message)
    middleware = RequestBodyLimitMiddleware(
        downstream, max_bytes=10, limited_path_prefixes=("/api/v1/projects/",),
        max_concurrent_uploads=1,
    )
    async def check():
        scope={"type":"http","method":"POST","path":"/api/v1/projects/p/sources/upload-csv","headers":[(b"content-length",b"11")]}
        await middleware(scope, receive, send)
        assert middleware._upload_slots._value == 1
    asyncio.run(check())


def test_upload_cap_does_not_apply_to_other_project_routes():
    events, parse_started = run_middleware(
        [(b"content-length", b"11")],
        [{"type": "http.request", "body": b"ignored", "more_body": False}],
        path="/api/v1/projects/p/claims",
    )
    assert events[0]["status"] == 200
    assert parse_started is True


def test_upload_cap_does_not_apply_to_non_post_methods():
    events, parse_started = run_middleware(
        [(b"content-length", b"11")],
        [{"type": "http.request", "body": b"ignored", "more_body": False}],
        method="GET",
    )
    assert events[0]["status"] == 200
    assert parse_started is True
