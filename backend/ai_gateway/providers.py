import json
from typing import Protocol

from backend.ai_gateway.schemas import ExtractionResult


class ProviderError(RuntimeError):
    def __init__(self, code: str, message: str, *, retryable: bool = False):
        self.code = code
        self.retryable = retryable
        super().__init__(message)


class Provider(Protocol):
    name: str
    model: str
    def extract(self, content: bytes, mime_type: str, schema: type[ExtractionResult]) -> ExtractionResult: ...


def parse_structured_response(text: str, schema: type[ExtractionResult]) -> ExtractionResult:
    try:
        return schema.model_validate(json.loads(text))
    except Exception as exc:
        raise ProviderError("INVALID_MODEL_RESPONSE", "AI provider response did not match the required evidence schema.") from exc


class GeminiProvider:
    name = "gemini"

    def __init__(self, api_key: str, model: str, timeout_seconds: float):
        try:
            from google import genai
        except ImportError as exc:
            raise ProviderError("PROVIDER_UNAVAILABLE", "Install the optional Gemini dependency to enable AI extraction.") from exc
        self.model = model
        self._client = genai.Client(api_key=api_key, http_options={"timeout": int(timeout_seconds * 1000)})

    def extract(self, content: bytes, mime_type: str, schema: type[ExtractionResult]) -> ExtractionResult:
        from google.genai import types
        prompt = ("Extract only explicitly visible engineering observations from this evidence. "
                  "Do not infer missing values, units, identities, or times. Return empty observations if none. "
                  "Keep supporting_text short and literal; use page_number only when identifiable. "
                  "Confidence is model self-assessment, not calibrated probability.")
        try:
            response = self._client.models.generate_content(
                model=self.model,
                contents=[prompt, types.Part.from_bytes(data=content, mime_type=mime_type)],
                config=types.GenerateContentConfig(response_mime_type="application/json", response_schema=schema),
            )
            if not response.text:
                raise ProviderError("EMPTY_MODEL_RESPONSE", "The AI provider returned no structured observations.")
            return parse_structured_response(response.text, schema)
        except ProviderError:
            raise
        except Exception as exc:
            # Do not forward provider payloads; they can contain source content.
            status = getattr(exc, "status_code", None) or getattr(exc, "code", None)
            retryable = status == 429 or (isinstance(status, int) and 500 <= status <= 599)
            code = "PROVIDER_RATE_LIMITED" if status == 429 else ("PROVIDER_TIMEOUT" if status in {408, 504} else "PROVIDER_FAILURE")
            message = "AI provider timed out." if code == "PROVIDER_TIMEOUT" else ("AI provider is rate limited." if code == "PROVIDER_RATE_LIMITED" else "AI extraction failed. Retry later or inspect provider configuration.")
            raise ProviderError(code, message, retryable=retryable) from exc
