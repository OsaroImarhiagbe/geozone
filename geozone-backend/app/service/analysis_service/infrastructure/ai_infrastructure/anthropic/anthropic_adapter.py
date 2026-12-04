# from app.service.analysis_service.schemas.analysis_schema import (GenerateRequest,GenerateResponse,TokenUsage)

from app.core.config import Settings

from app.service.analysis_service.infrastructure.ai_infrastructure.anthropic.client import anthropic_client

settings = Settings()

class AnthropicAdapter:
    def __init__(self):
        self.client = anthropic_client

    async def stream_message(self, prompt):
        async with self.client.messages.stream(
            model=settings.model,
            max_tokens=settings.max_tokens,
            system=prompt.system,
            messages=prompt.messages,
        ) as stream:
            async for text in stream.text_stream:
                yield text
            yield await stream.get_final_message()  # last item: usage/stop_reason


