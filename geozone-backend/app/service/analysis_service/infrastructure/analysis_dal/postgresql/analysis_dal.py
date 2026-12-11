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

REFRESHED_ON_CONFLICT = ("model", "status", "usage", "facts", "flags", "analysis", "generated_at")

class AnalysisRepository:
    """
            Data access layer for AI analyses.

            Read path : Redis -> Postgres (re-warm Redis on a DB hit) -> None
            Write path: Postgres upsert (source of truth) -> Redis SETEX (best effort)

            Redis is a cache only. A Redis failure must never fail the request.
"""
    def __init__(self,db:AsyncSession):
        self._db = db
        
    async def _save_analysis(self,envelope: AnalysisEnvelope, usage: dict | None) -> None:
            """
            Upsert the analysis into Postgres, then write it through to Redis.

            Upsert (not plain insert) so two concurrent first requests for the same
            parcel/persona don't fail on the unique constraint; last write wins.
            The DB commit happens BEFORE the cache write so Redis never holds data
            that was rolled back.
                    """
            dump = envelope.model_dump(mode="json")
            meta = envelope.meta
            stmt = insert(Analysis).values(
                parcel_id=UUID(envelope.facts.parcel_id),
                prompt_version=meta.prompt_version,
                ordinance_version=meta.ordinance_version,
                model=meta.model,
                status=envelope.status,
                usage=usage,
                facts=dump["facts"],
                flags=dump["flags"],
                analysis=dump["analysis"],
                generated_at=meta.generated_at,
            )
            stmt = stmt.on_conflict_do_update(
                constraint="uq_analysis_parcel_versions",
                set_={c: getattr(stmt.excluded, c) for c in REFRESHED_ON_CONFLICT},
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
        row = result.scalar_one_or_none()

        if row is None:
             return None
        return {
            "status": row.status,
            "facts": row.facts,
            "flags": row.flags,
            "analysis": row.analysis,
            "meta": {
                "cached": False,
                "generated_at": row.generated_at,
                "model": row.model,
                "prompt_version": row.prompt_version,
                "ordinance_version": row.ordinance_version,
            },
        }

















