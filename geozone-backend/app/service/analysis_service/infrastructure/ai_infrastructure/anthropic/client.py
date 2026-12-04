from anthropic import AsyncAnthropic

from app.core.config import Settings

settings = Settings()

anthropic_client = AsyncAnthropic(
    api_key=settings.api_key,
)