from apps.api.main import configured_cors_origins
from fastapi.testclient import TestClient
from apps.api.main import app


def test_default_cors_allowlist_includes_explicit_local_ui_origins(monkeypatch):
    monkeypatch.delenv("PRAMREKHA_CORS_ORIGINS", raising=False)
    origins = configured_cors_origins()
    assert "http://localhost:5173" in origins
    assert "http://127.0.0.1:5173" in origins
    for port in (5181, 5182):
        assert f"http://localhost:{port}" in origins
        assert f"http://127.0.0.1:{port}" in origins
    assert "*" not in origins


def test_cors_allowlist_can_be_configured_explicitly(monkeypatch):
    monkeypatch.setenv("PRAMREKHA_CORS_ORIGINS", "https://ui.example, http://localhost:5182,")
    assert configured_cors_origins() == ["https://ui.example", "http://localhost:5182"]


def test_preflight_allows_isolated_ui_origin_but_rejects_unrelated_origin(monkeypatch):
    monkeypatch.delenv("PRAMREKHA_CORS_ORIGINS", raising=False)
    with TestClient(app) as test_client:
        allowed = test_client.options(
            "/api/v1/projects",
            headers={
                "Origin": "http://localhost:5182",
                "Access-Control-Request-Method": "GET",
            },
        )
        assert allowed.status_code == 200
        assert allowed.headers["access-control-allow-origin"] == "http://localhost:5182"

        rejected = test_client.options(
            "/api/v1/projects",
            headers={
                "Origin": "https://unrelated.example",
                "Access-Control-Request-Method": "GET",
            },
        )
        assert "access-control-allow-origin" not in rejected.headers
