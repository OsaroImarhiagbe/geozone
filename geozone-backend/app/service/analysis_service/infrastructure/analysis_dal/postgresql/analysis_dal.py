from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


from sqlalchemy.dialects.postgresql import insert
# from redis.exceptions import RedisError
from sqlalchemy import text,func

from app.service.analysis_service.schemas.analysis_schema import(
    AnalysisEnvelope
)
from app.service.analysis_service.infrastructure.models.analysis import Analysis
from uuid import UUID

from app.core.config import Settings

settings = Settings()


class AnalysisRepository:
    """
            Data access layer for AI analyses.

            Read path : Redis -> Postgres (re-warm Redis on a DB hit) -> None
            Write path: Postgres upsert (source of truth) -> Redis SETEX (best effort)

            Redis is a cache only. A Redis failure must never fail the request.
"""
    def __init__(self,db:AsyncSession):
        self._db = db
        
    async def _save_analysis(self,envelope: AnalysisEnvelope, usage: dict) -> None:
            """
            Upsert the analysis into Postgres, then write it through to Redis.

            Upsert (not plain insert) so two concurrent first requests for the same
            parcel/persona don't fail on the unique constraint; last write wins.
            The DB commit happens BEFORE the cache write so Redis never holds data
            that was rolled back.
                    """
            stmt = insert(Analysis).values(
                parcel_id=envelope.facts.parcel_id,
                prompt_version=settings.prompt_version,
                ordinance_version=settings.ordinance_version,
                payload=envelope.model_dump(mode="json"),
                model=settings.model,
                usage=usage,
            )
            stmt = stmt.on_conflict_do_update(
                index_elements=["parcel_id", "prompt_version", "ordinance_version"],
                set_={"payload": envelope.model_dump(mode="json"), "model": settings.model, "usage": usage, "updated_at": func.now()},
            )

            await self._db.execute(stmt)

    async def _get_analysis(self,parcel_id:UUID,prompt_version:str,ordinance_version:str) -> dict | None:
        """ Database layer function queries analysis table for analysis by parcel id"""

        sql = text(
             """
                SELECT * 
                FROM analysis
                WHERE parcel_id = :parcel_id
                    AND prompt_version = :prompt_version
                    AND ordinance_version = :ordinance_version
            """
        )
        params = {"parcel_id":parcel_id,"prompt_version":prompt_version,"ordinance_version":ordinance_version}
        result = await self._db.execute(sql,params)
        return result.scalar_one_or_none()

    



    # async def get(self, parcel_id: str, prompt_version: str, ordinance_version: str) -> dict | None:
    #     stmt = select(Analysis.payload).where(
    #         Analysis.parcel_id == parcel_id,
    #         Analysis.prompt_version == prompt_version,
    #         Analysis.ordinance_version == ordinance_version,
    #     )
    #     async with self._session_factory() as session:
    #         return (await session.execute(stmt)).scalar_one_or_none()















