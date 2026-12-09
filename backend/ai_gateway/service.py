from backend.ai_gateway.config import config
from backend.ai_gateway.providers import GeminiProvider, ProviderError
from backend.ai_gateway.schemas import ExtractionResult
import time


def extract(content: bytes, mime_type: str) -> tuple[ExtractionResult, str, str]:
    if config.provider != "gemini":
        raise ProviderError("PROVIDER_UNAVAILABLE", "No local model provider is configured; evidence was not processed.")
    if not config.api_key:
        raise ProviderError("AI_NOT_CONFIGURED", "Set GEMINI_API_KEY on the backend to enable AI extraction.")
    provider = GeminiProvider(config.api_key, config.model, config.timeout_seconds)
    for attempt in range(2):
        try:
            result = provider.extract(content, mime_type, ExtractionResult)
            return result, provider.name, provider.model
        except ProviderError as exc:
            if not exc.retryable or attempt == 1:
                raise
            time.sleep(0.25)
    raise ProviderError("PROVIDER_FAILURE", "AI extraction failed.")
