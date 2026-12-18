from typing import Annotated, AsyncGenerator

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db.dependecies import ( get_anon_db, get_auth_db)
from app.service.analysis_service.infrastructure import (
    AnalysisCacheRepository,
    AnalysisRepository)
from app.service.analysis_service.service.analysis import AnalysisService
from app.service.parcels_service.service.parcels import ParcelsService
from app.infrastructure.redis import RedisClient
from app.service.analysis_service.infrastructure.ai_infrastructure.anthropic.anthropic_adapter import AnthropicAdapter
from app.middleware.dependencies import get_authenticated_user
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

def get_anon_analysis_service(db: Annotated[AsyncSession, Depends(get_anon_db)],redis:RedisClient) -> AnalysisService:
    return build_analysis_service(db,redis)


async def get_db_for_request(current_user=Depends(get_authenticated_user)) -> AsyncGenerator[AsyncSession, None]:

    if current_user:
        async for db in get_auth_db():
            yield db
    else:
        async for db in get_anon_db():
            yield db

async def get_analysis_service(db: Annotated[AsyncSession, Depends(get_db_for_request)],redis:RedisClient) -> AnalysisService:

    return build_analysis_service(db, redis)


AnalysisServiceDependency = Annotated[AnalysisService, Depends(get_analysis_service)]

get_analysis_service_dependency = Annotated[AnalysisService, Depends(get_anon_analysis_service)]