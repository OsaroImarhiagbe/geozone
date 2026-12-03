
from typing import Annotated
from app.infrastructure.redis.client import redis_client
import redis.asyncio as redis
from fastapi import Depends
# Dependency to inject the client into routes
async def get_redis_database() -> redis.Redis:
    return redis_client

RedisClient = Annotated[redis.Redis, Depends(get_redis_database)]




