from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession


from app.service.auth_service.infrastructure.auth_dal import (
    AuthRedisRepository,
    AuthRepository
)

from app.service.auth_service.service.auth import AuthService

from typing import Annotated

from fastapi import Depends


from app.infrastructure.db.dependecies import get_auth_db
from app.infrastructure.redis import RedisClient
from redis.asyncio import Redis


get_database_dependency = Annotated[AsyncSession,Depends(get_auth_db)]


def build_auth_service(db: AsyncSession,redis:Redis) -> AuthService:
    repo = AuthRepository(db)
    cache = AuthRedisRepository(redis)
    auth_service = AuthService(repo=repo,cache=cache)
    return auth_service

def get_auth_service(db: get_database_dependency,redis:RedisClient) -> AuthService :
    return build_auth_service(db,redis)




#

# async def get_parcels_service(current_user = Depends(get_authenticated_user)) -> AsyncGenerator[ParcelsService, None]:

#     if current_user:
#         db_generator = get_auth_db()
#     else:
#         db_generator = get_anon_db()

#     return build_parcels_service(db_generator)

get_auth_service_dependency = Annotated[AuthService, Depends(get_auth_service)]