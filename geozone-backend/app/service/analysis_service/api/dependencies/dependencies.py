
from typing import Annotated, AsyncGenerator

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db.dependecies import get_auth_db
from app.service.analysis_service.infrastructure import (
    AnalysisCacheRepository,
    AnalysisRepository)
from app.service.analysis_service.service.analysis import AnalysisService
from app.service.parcels_service.service.parcels import ParcelsService
from app.infrastructure.redis import RedisClient
from app.service.analysis_service.infrastructure.ai_infrastructure.anthropic.anthropic_adapter import AnthropicAdapter
# @lru_cache
# def get_llm_gateway() -> LlmGateway:
#     return LlmGateway(
#         providers={
#             "anthropic": AnthropicAdapter(api_key=os.environ["ANTHROPIC_API_KEY"]),
#             "openai": OpenAiAdapter(api_key=os.environ["OPENAI_API_KEY"]),
#         },
#         default_provider="anthropic",
#     )

def build_analysis_service(db: AsyncSession,redis:RedisClient) -> AnalysisService:
    repo = AnalysisRepository(db)
    analysis_redis_repo = AnalysisCacheRepository(redis)
    parcel_service = ParcelsService(db)
    ai = AnthropicAdapter()
    analysis_service = AnalysisService(
        repo=repo,
        parcel_service=parcel_service,
        analysis_redis_repo=analysis_redis_repo,
        ai=ai)
    return analysis_service




def get_auth_analysis_service(db: Annotated[AsyncSession, Depends(get_auth_db)]) -> AnalysisService:
    return build_analysis_service(db)


get_analysis_service_dependency = Annotated[AnalysisService, Depends(get_auth_analysis_service)]