from typing import Annotated, AsyncGenerator
from app.infrastructure.redis import RedisClient
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from redis.asyncio import Redis
from app.infrastructure.db.dependecies import ( get_anon_db, get_auth_db, get_db_for_request)
from app.service.parcels_service.infrastructure.parcels_dal.postgresql.parcels_dal import ParcelsRepository
from app.service.parcels_service.service.parcels import ParcelsService
from app.middleware.dependencies import get_authenticated_user



def build_parcels_service(db: AsyncSession) -> ParcelsService:
    repo = ParcelsRepository(db=db)
    service = ParcelsService(repo=repo)
    return service


def get_anon_parcels_service(db: Annotated[AsyncSession, Depends(get_anon_db)]) -> ParcelsService:
    return build_parcels_service(db)

def get_auth_parcels_service(db: Annotated[AsyncSession, Depends(get_auth_db)]) -> ParcelsService:
    return build_parcels_service(db)

async def get_parcel_service(db: Annotated[AsyncSession, Depends(get_anon_db)]) -> ParcelsService:
    return build_parcels_service(db)

ParcelServiceDependency = Annotated[ParcelsService, Depends(get_parcel_service)]