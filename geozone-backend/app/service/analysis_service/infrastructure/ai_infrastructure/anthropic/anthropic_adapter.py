# from app.service.analysis_service.schemas.analysis_schema import (GenerateRequest,GenerateResponse,TokenUsage)
from app.core.config import Settings
from app.service.analysis_service.infrastructure.ai_infrastructure.anthropic.client import anthropic_client
from app.service.analysis_service.schemas.analysis_schema import AnalysisContent, AnalysisPrompt

settings = Settings()

TOOL_NAME = "submit_analysis"
ANALYSIS_TOOL = {
    "name": TOOL_NAME,
    "description": "Submit the grounded zoning analysis for this parcel.",
    "input_schema": AnalysisContent.model_json_schema(),
}


class AnalysisGenerationError(Exception):
    """The model did not return a usable tool call."""


class AnthropicAdapter:
    def __init__(self, client=anthropic_client):
        self._client = client

    async def generate(self, prompt: AnalysisPrompt) -> tuple[dict, dict]:
        """Force the submit_analysis tool and return (tool_input, token_usage)."""
        # messages.stream avoids the SDK's long-request guard; we only need the final message.
        async with self._client.messages.stream(
            model=settings.model,
            max_tokens=settings.max_tokens,
            system=prompt.system,
            messages=prompt.messages,
            tools=[ANALYSIS_TOOL],
            tool_choice={"type": "tool", "name": TOOL_NAME},
        ) as stream:
            final = await stream.get_final_message()

        if final.stop_reason == "max_tokens":
            raise AnalysisGenerationError("response truncated at max_tokens")
        block = next((b for b in final.content if b.type == "tool_use"), None)
        if block is None:
            raise AnalysisGenerationError("no tool call in response")

        usage = {"input": final.usage.input_tokens, "output": final.usage.output_tokens}
        return block.input, usage


