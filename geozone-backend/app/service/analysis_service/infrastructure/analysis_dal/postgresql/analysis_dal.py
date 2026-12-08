from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession



# from redis.exceptions import RedisError
from sqlalchemy import text
from sqlalchemy.dialects.postgresql import insert as pg_insert


from app.service.analysis_service.infrastructure.models.analysis import Analysis
from app.service.analysis_service.schemas.analysis_schema import(
    AnalysisResponse,
    ParcelFacts,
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
        
    async def save_analysis(self,redis,response: AnalysisResponse) -> AnalysisResponse:
            """
            Upsert the analysis into Postgres, then write it through to Redis.

            Upsert (not plain insert) so two concurrent first requests for the same
            parcel/persona don't fail on the unique constraint; last write wins.
            The DB commit happens BEFORE the cache write so Redis never holds data
            that was rolled back.
                    """
            
            # meta = response.meta

            # values = {
            #     "parcel_id": response.facts.parcel_id,
            #     "persona": meta.persona.value,
            #     "ordinance_version": meta.ordinance_version,
            #     "prompt_version": meta.prompt_version,
            #     "model": meta.model,
            #     "status": response.status,
            #     "facts": response.facts.model_dump(mode="json"),
            #     "flags": [f.model_dump(mode="json") for f in response.flags],
            #     "analysis": (
            #         response.analysis.model_dump(mode="json") if response.analysis else None
            #     ),
            #     "data_freshness": [d.model_dump(mode="json") for d in meta.data_freshness],
            #     "generated_at": meta.generated_at,
            # }

            # stmt = pg_insert(ParcelAnalysis).values(**values)
            # stmt = stmt.on_conflict_do_update(
            #     constraint="uq_parcel_analysis_variant",
            #     set_={
            #         "model": stmt.excluded.model,
            #         "status": stmt.excluded.status,
            #         "facts": stmt.excluded.facts,
            #         "flags": stmt.excluded.flags,
            #         "analysis": stmt.excluded.analysis,
            #         "data_freshness": stmt.excluded.data_freshness,
            #         "generated_at": stmt.excluded.generated_at,
            #     },
            # )

            # await session.execute(stmt)
            # await session.commit()

            # key = cache_key(
            #     values["parcel_id"], values["persona"],
            #     values["ordinance_version"], values["prompt_version"],
            # )
            # await _cache_set(redis, key, response)
            # return response
    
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


    # async def save(self, parcel_id, result: AnalysisResponse, usage: dict | None = None) -> None:
    #     """
    #     Postgres is the source of truth, Redis is best-effort.
    #     Postgres failure raises (caller decides); Redis failure is logged and swallowed.
    #     """
    #     await self.__repo.upsert_analysis(          # opens its OWN short-lived session
    #         parcel_id=parcel_id,
    #         prompt_version=PROMPT_VERSION,
    #         payload=result.model_dump(mode="json"),
    #         model=settings.model,
    #         usage=usage,
    #     )
    #     try:
    #         await self.__cache.set(
    #             self.cache_key(parcel_id),
    #             result.model_dump_json(),
    #             ex=CACHE_TTL_SECONDS,
    #         )
    #     except RedisError:
    #         logger.warning("analysis cache write failed", parcel_id=str(parcel_id))

    



















