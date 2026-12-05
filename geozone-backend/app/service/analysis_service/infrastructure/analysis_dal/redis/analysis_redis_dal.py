from app.infrastructure.redis import RedisClient

from app.service.analysis_service.schemas.analysis_schema import AnalysisResponse
from app.exceptions.base import NotFoundError

import logging

logger = logging.getLogger(__name__)

class AnalysisCacheRepository:
    def __init__(self, redis: RedisClient):
        self.__client = redis


    def cache_key(self,parcel_id: int,user_id:str) -> str:
        return f"geozone:ai-anlysis:v1:user:{user_id}:parcel:{parcel_id}"
        #geozone:ai-analysis:v1:user:{user_id}:parcel:{parcel_id}:{input_hash}

    
    async def _cache_get(self,key: str) -> AnalysisResponse | None:
            # grab item based of key in redis
            raw = await self.__client.get(key)

            if raw is None:
                logger.warning(f"item with key:{key} not found")
                raise NotFoundError(f"item with key:{key} not found in ")
        # try:
        # except RedisError:
        #     logger.warning("Redis GET failed for %s", key, exc_info=True)
        #     return None
        # try:
        #     return AnalysisResponse.model_validate_json(raw)
        # except ValueError:
        #     # Schema changed or corrupt entry: treat as a miss and drop it
        #     logger.warning("Invalid cached analysis at %s, evicting", key)
        #     try:
        #         await redis.delete(key)
        #     except RedisError:
        #         pass
        #     return None
    async def _cache_set(self,key: str, response: AnalysisResponse) -> None:
        try:
            await self.__client.set(key, response.model_dump_json(), ex=CACHE_TTL_SECONDS)
        except RedisError:
            logger.warning("Redis SET failed for %s", key, exc_info=True)