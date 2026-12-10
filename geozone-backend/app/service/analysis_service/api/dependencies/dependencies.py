
from typing import Annotated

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
from redis.asyncio import Redis


def build_analysis_service(db: AsyncSession,redis:Redis) -> AnalysisService:
    repo = AnalysisRepository(db)
    cache = AnalysisCacheRepository(redis)
    parcel_service = ParcelsService(db)
    ai = AnthropicAdapter()
    analysis_service = AnalysisService(
        repo=repo,
        parcel_service=parcel_service,
        cache=cache,
        ai=ai)
    return analysis_service




def get_auth_analysis_service(db: Annotated[AsyncSession, Depends(get_auth_db)],redis:RedisClient) -> AnalysisService:
    return build_analysis_service(db,redis)


get_analysis_service_dependency = Annotated[AnalysisService, Depends(get_auth_analysis_service)]