from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession



# from redis.exceptions import RedisError
from sqlalchemy import text

from app.service.analysis_service.schemas.analysis_schema import(
    AnalysisEnvelope
)

from uuid import UUID


class AnalysisRepository:
    """
            Data access layer for AI analyses.

            Read path : Redis -> Postgres (re-warm Redis on a DB hit) -> None
            Write path: Postgres upsert (source of truth) -> Redis SETEX (best effort)

            Redis is a cache only. A Redis failure must never fail the request.
"""
    def __init__(self,db:AsyncSession):
        self.__db = db
        
    async def _save_analysis(envelope: AnalysisEnvelope, usage: dict) -> None:
            """
            Upsert the analysis into Postgres, then write it through to Redis.

            Upsert (not plain insert) so two concurrent first requests for the same
            parcel/persona don't fail on the unique constraint; last write wins.
            The DB commit happens BEFORE the cache write so Redis never holds data
            that was rolled back.
                    """
            #   """Postgres is the source of truth (raises); Redis is best-effort."""
            #         await self._repo.upsert(
            #             parcel_id=envelope.facts.parcel_id,
            #             prompt_version=PROMPT_VERSION,
            #             ordinance_version=settings.ordinance_version,
            #             payload=envelope.model_dump(mode="json"),
            #             model=settings.model,
            #             usage=usage,
            #         )
    
    async def get_analysis(self,parcel_id:UUID) -> AnalysisResponse | None:
        """ Database layer function queries analysis table for analysis by parcel id"""

        sql = text(
             """
                SELECT * 
                FROM analysis
                WHERE parcel_id = : parcel_id
            """
        )
        params = {"parcel_id":parcel_id}
        result = await self.__db.execute(sql,params)

        return result.scalar_one_or_none()

    
    # async def _save(self, envelope: AnalysisEnvelope, usage: dict) -> None:
    #     """Postgres is the source of truth (raises); Redis is best-effort."""
    #     await self._repo.upsert(
    #         parcel_id=envelope.facts.parcel_id,
    #         prompt_version=PROMPT_VERSION,
    #         ordinance_version=settings.ordinance_version,
    #         payload=envelope.model_dump(mode="json"),
    #         model=settings.model,
    #         usage=usage,
    #     )
    #     await self._write_cache(self._cache_key(envelope.facts.parcel_id), envelope)


    



















