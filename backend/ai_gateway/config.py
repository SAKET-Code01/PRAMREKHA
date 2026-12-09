import os


class GatewayConfig:
    @property
    def provider(self) -> str:
        return os.getenv("PRAMREKHA_AI_PROVIDER", "gemini").lower()

    @property
    def model(self) -> str:
        # Google retired gemini-2.5-flash on 2026-12-01 and routes the old
        # identifier to gemini-3.5-flash-lite. Keep the configured model explicit.
        return os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

    @property
    def api_key(self) -> str | None:
        return os.getenv("GEMINI_API_KEY")

    @property
    def timeout_seconds(self) -> float:
        return min(max(float(os.getenv("GEMINI_TIMEOUT_SECONDS", "45")), 1), 120)


config = GatewayConfig()
