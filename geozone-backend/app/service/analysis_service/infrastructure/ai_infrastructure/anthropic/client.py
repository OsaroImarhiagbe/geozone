from anthropic import AsyncAnthropic

from app.core.config import Settings

settings = Settings()

anthropic_client = AsyncAnthropic(
    api_key=settings.api_key.get_secret_value(),
)


async def get_claude_client():
    async with anthropic_client as client:
        try:
            yield client
        finally:
            await client.close()