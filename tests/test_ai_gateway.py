import json
import io

import pytest
from pydantic import ValidationError

from backend.ai_gateway import service
from backend.ai_gateway.providers import ProviderError, parse_structured_response
from backend.ai_gateway.schemas import ExtractionResult
from backend.ai_gateway.config import GatewayConfig


def test_gateway_defaults_to_current_gemini_flash_lite(monkeypatch):
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    assert GatewayConfig().model == "gemini-3.5-flash-lite"


def test_structured_observation_schema_rejects_invalid_confidence_and_bounds():
    with pytest.raises(ValidationError):
        ExtractionResult.model_validate({"observations": [{"property": "temperature", "value": "80", "confidence": 1.5}]})
    result = ExtractionResult.model_validate({"observations": [{"property": "temperature", "value": "unknown", "unit": None, "page_number": None}]})
    assert result.observations[0].unit is None
    assert result.observations[0].value == "unknown"


def test_invalid_provider_json_is_rejected_without_echoing_response():
    with pytest.raises(ProviderError) as error:
        parse_structured_response('{"observations":[{"property":"temp","value":"82","confidence":9}]}', ExtractionResult)
    assert error.value.code == "INVALID_MODEL_RESPONSE"
    assert "82" not in str(error.value)


def test_missing_gemini_key_returns_clear_configuration_error(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(ProviderError, match="Set GEMINI_API_KEY") as error:
        service.extract(b"pdf", "application/pdf")
    assert error.value.code == "AI_NOT_CONFIGURED"


def test_provider_adapter_validates_json_and_returns_metadata(monkeypatch):
    class FakeProvider:
        name = "gemini"
        model = "test-model"
        def __init__(self, *args): pass
        def extract(self, content, mime, schema):
            return schema.model_validate_json(json.dumps({"observations": [{"property": "temperature", "value": "82", "unit": "degC"}]}))
    monkeypatch.setenv("GEMINI_API_KEY", "test-only")
    monkeypatch.setattr(service, "GeminiProvider", FakeProvider, raising=False)
    result, provider, model = service.extract(b"mock", "image/png")
    assert result.observations[0].value == "82"
    assert (provider, model) == ("gemini", "test-model")


def test_gateway_retries_transient_failure_once_only(monkeypatch):
    calls = []
    class RetryProvider:
        name = "gemini"
        model = "test-model"
        def __init__(self, *args): pass
        def extract(self, content, mime, schema):
            calls.append(1)
            if len(calls) == 1:
                raise ProviderError("PROVIDER_RATE_LIMITED", "rate limited", retryable=True)
            return schema.model_validate({"observations": []})
    monkeypatch.setenv("GEMINI_API_KEY", "test-only")
    monkeypatch.setattr(service, "GeminiProvider", RetryProvider)
    result, _, _ = service.extract(b"mock", "image/png")
    assert result.observations == []
    assert len(calls) == 2


def test_ai_route_requires_external_consent_and_reports_missing_key(client, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    project = client.post("/api/v1/projects", json={"name": "AI source consent"}).json()
    image = b"\x89PNG\r\n\x1a\n" + b"mock-image-bytes"
    uploaded = client.post(
        f"/api/v1/projects/{project['id']}/sources/upload-image",
        files={"file": ("drawing.png", io.BytesIO(image), "image/png")},
    )
    assert uploaded.status_code == 201, uploaded.text
    source_id = uploaded.json()["source_id"]
    consent = client.post(f"/api/v1/sources/{source_id}/ai-extract")
    assert consent.status_code == 400
    assert consent.json()["detail"]["code"] == "EXTERNAL_PROCESSING_CONFIRMATION_REQUIRED"
    missing_key = client.post(f"/api/v1/sources/{source_id}/ai-extract?external_processing_confirmed=true")
    assert missing_key.status_code == 503
    assert missing_key.json()["detail"]["code"] == "AI_NOT_CONFIGURED"
