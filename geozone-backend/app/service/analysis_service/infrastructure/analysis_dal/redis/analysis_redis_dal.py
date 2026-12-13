from app.infrastructure.redis import RedisClient

from app.service.analysis_service.schemas.analysis_schema import (
    AnalysisEnvelope,
)
from app.core.config import Settings
from redis.exceptions import RedisError
import structlog
from redis.asyncio import Redis

from app.service.analysis_service.infrastructure.analysis_dal.postgresql.analysis_dal import AnalysisRepository

logger = structlog.get_logger(__name__)
settings = Settings()

CACHE_TTL_SECONDS = 60 * 60 * 24 * 7

class AnalysisCacheRepository:
    def __init__(self, redis: Redis):
        self._cache = redis


    @staticmethod
    def _cache_key(parcel_id: str) -> str:
         return f"geozone:analysis:{settings.prompt_version}:{settings.ordinance_version}:{parcel_id}"
    
    async def _read_cache(self, parcel_id: str) -> AnalysisEnvelope | None:
           key = self._cache_key(parcel_id)
           try:
               if raw := await self._cache.get(key):
                   return AnalysisEnvelope.model_validate_json(raw)
           except RedisError:
               logger.warning("analysis cache read failed", parcel_id=parcel_id)

        ## review this code tomorrow 
           payload = await AnalysisRepository._get_analysis(parcel_id, settings.prompt_version,settings.ordinance_version)
           if payload is None:
               return None
           envelope = AnalysisEnvelope.model_validate(payload)
           await self._write_cache(key, envelope)
           return envelope
    
    async def _write_cache(self, key: str, envelope: AnalysisEnvelope) -> None:
            try:
                await self._cache.set(key, envelope.model_dump_json(), ex=CACHE_TTL_SECONDS)
            except RedisError:
                logger.warning("analysis cache write failed", key=key)