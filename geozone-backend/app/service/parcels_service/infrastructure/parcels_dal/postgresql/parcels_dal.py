from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from sqlalchemy.dialects.postgresql import insert
from uuid import UUID
from app.service.analysis_service.schemas.analysis_schema import (
    OrdinanceSectionIn,
    OrdinanceSectionRead,
)
from app.service.parcels_service.schemas.parcel_schema import (
    ParcelQuery,
    ParcelFacts,
)
from app.service.parcels_service.infrastructure.models import OrdinanceSection
import structlog
from app.core.config import Settings

settings = Settings()
logger = structlog.get_logger(__name__)

class ParcelsRepository:
    def __init__(self, db: AsyncSession):
        self._db = db
        
    async def get_parcels_geojson(self, bbox: ParcelQuery, limit: int = 20000) -> str:
        where = (
            "WHERE geometry && ST_MakeEnvelope(:min_lng, :min_lat, :max_lng, :max_lat, 4326)"
            if bbox.has_bbox else ""
        )
        sql = text(f"""
            SELECT json_build_object(
                'type', 'FeatureCollection',
                'name', 'RealEstate_Parcels',
                'features', COALESCE(json_agg(f.feature), '[]'::json)
            )::text
            FROM (
                SELECT DISTINCT ON (md5(ST_AsBinary(geometry)))
                    json_build_object(
                        'type', 'Feature',
                        'properties', json_build_object(
                            'parcel_id',parcel_id, 'pid', pid, 'address', address, 'zone_code', zone_code,
                            'land_desc', land_desc, 'land_sf', land_sf
                        ),
                        'geometry', ST_AsGeoJSON(geometry, 6)::json
                    ) AS feature
                FROM parcels
                {where}
                ORDER BY md5(ST_AsBinary(geometry))
                LIMIT :limit
            ) f
        """)
        params = {"limit": limit}
        if bbox.has_bbox:
            params.update(bbox.model_dump())
        result = await self._db.execute(sql, params)
        return result.scalar_one()

    async def get_parcel_by_id(self,parcel_id:UUID) -> str | None:
        """
        Grab a parcel by its id and return.
        """
        sql = text("""
            SELECT parcel_id
            FROM parcels
            WHERE parcel_id = :parcel_id
        """)
        result = await self._db.execute(sql,{"parcel_id":parcel_id})
        ## may need to loop to get results
        logger.info("return parcel with id", parcel_id=parcel_id)
        return result.scalar_one_or_none()

    async def get_parcel_information(self,parcel_id:UUID) -> ParcelFacts | None:
        sql = text("""
            SELECT
                p.parcel_id,
                p.pid,
                p.address,
                z.zone_code,
                c.zone_description AS zone_description,
                z.ordinance,
                ST_Area(ST_Transform(p.geometry, CAST(4326 AS integer))) AS lot_area_sqft,
                ov.overlays,
                am.adopted_date,
                am.from_zone,
                am.to_zone
            FROM parcels p
            JOIN LATERAL (
                select
                    zn.zone_code,
                    zn.ordinance
                FROM zoning zn
                WHERE ST_Intersects(zn.geometry, ST_PointOnSurface(p.geometry))
                ORDER BY ST_Area(ST_Intersection(zn.geometry, p.geometry)) DESC
                LIMIT 1
            ) z ON true
            LEFT JOIN zoning_land_use_codes c ON c.zone_code = z.zone_code
            LEFT JOIN LATERAL (
                SELECT 
                    a.adopted_date,
                    a.from_zone,
                    a.to_zone
                FROM zoning_map_amendments a
                WHERE a.ordinance_number = z.ordinance
                ORDER BY a.adopted_date DESC
                LIMIT 1
            ) am ON true
            LEFT JOIN LATERAL (
                SELECT COALESCE(
                    json_agg(json_build_object('layer', layer, 'name', height_dis, 'overlap_pct', round(pct::numeric, 1))
                        ORDER BY pct DESC), '[]'::json) AS overlays
            FROM (
                SELECT 'height' AS layer, h.height_dis,
                    100 * ST_Area(ST_Intersection(h.geometry, p.geometry)) / ST_Area(p.geometry) AS pct
                FROM height_districts h 
                WHERE ST_Intersects(h.geometry, p.geometry)
                UNION ALL
                SELECT 'historic', h.hist_dist,
                    100 * ST_Area(ST_Intersection(h.geometry, p.geometry)) / ST_Area(p.geometry)
                FROM historic_districts h
                WHERE ST_Intersects(h.geometry, p.geometry)
                UNION ALL
                SELECT 'parking', k.zone_park,
                        100 * ST_Area(ST_Intersection(k.geometry, p.geometry)) / ST_Area(p.geometry)
                    FROM parking_districts k WHERE ST_Intersects(k.geometry, p.geometry)
                ) x
                WHERE pct > 1
            ) ov ON true
            WHERE p.parcel_id = :parcel_id
            """)

        result = await self._db.execute(sql, {"parcel_id": parcel_id, "srid": settings.srid})
        row = result.mappings().first()   # None if no parcel -> raise NotFoundError

        return ParcelFacts.model_validate(row) if row is not None else None

    async def get_sections(self, tags: list[str], ordinance_version: str | None) -> list[OrdinanceSectionRead]:
        sql = text("""
                SELECT *
                FROM ordinance_sections
                WHERE applies_to && CAST(:tags AS text[])
                ORDER BY number
            """)
        # stmt = (
        #     select(OrdinanceSection)
        #     .where(
        #         OrdinanceSection.applies_to.overlap(tags),
        #         OrdinanceSection.ordinance_version == ordinance_version,
        #     )
        #     .order_by(OrdinanceSection.number)
        # )
        params = {"tags":tags}
        rows = await self._db.execute(sql,params)
        result = rows.scalar_one_or_none()
        return [OrdinanceSectionRead.model_validate(r, from_attributes=True) for r in result]

    # async def upsert_many(self, items: list[OrdinanceSectionIn]) -> None:
    #     stmt = insert(OrdinanceSection).values([i.model_dump() for i in items])
    #     stmt = stmt.on_conflict_do_update(
    #         index_elements=["number", "ordinance_version"],
    #         set_={c: getattr(stmt.excluded, c) for c in ("title", "article", "text", "applies_to", "source_url")},
    #     )

    #     await self._db.execute(stmt)


    #    async def get_sections(self, tags: list[str], ordinance_version: str) -> list[OrdinanceSectionRead]:
    #         stmt = (
    #             select(OrdinanceSection)
    #             .where(
    #                 OrdinanceSection.applies_to.overlap(tags),
    #                 OrdinanceSection.ordinance_version == ordinance_version,
    #             )
    #             .order_by(OrdinanceSection.number)
    #         )
    #         async with self._session_factory() as session:
    #             rows = (await session.execute(stmt)).scalars().all()
    #         return [OrdinanceSectionRead.model_validate(r, from_attributes=True) for r in rows]


   