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

    async def create_message(self,prompt):
        # model = request.model or "claude-sonnet-4-6"


        # system_prompt = next(
        #     (m.content for m in request.messages if m.role == "system"),
        #     None,
        # )
        # chat_messages = [
        #     {"role": m.role, "content": m.content}
        #     for m in request.messages
        #     if m.role != "system"
        # ]

        # response = await self.client.messages.create(
        #     model=model,
        #     max_tokens=request.max_tokens,
        #     temperature=request.temperature,
        #     system=system_prompt,
        #     messages=chat_messages,
        # )

        # We will stream the response back to the client
        stream = await self.client.messages.create(
            model=settings.model,
            max_tokens=settings.max_tokens,
            system=prompt.system,
            messages=prompt.messages,
            stream=True
        )
        async for event in stream:
            print(event.type)
        # text = "".join(
        #     block.text for block in response.content if block.type == "text"
        # )

