from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from sqlalchemy.dialects.postgresql import insert



from app.service.analysis_service.schemas.analysis_schema import (
    OrdinanceSectionIn,
    OrdinanceSectionRead,
)
from app.service.parcels_service.schemas.parcel_schema import (ParcelQuery,ParcelMetadata,ParcelIdStr)
from app.service.parcels_service.infrastructure.models import OrdinanceSection

from app.core.config import Settings

settings = Settings()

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
                            'pid', pid, 'address', address, 'zone_code', zone_code,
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

    async def get_parcel_by_id(self,pid:ParcelIdStr) -> ParcelIdStr | None:
        """
        Grab a parcel by its id and return.
        """

        sql = text("""
            SELECT parcel_id
            FROM parcels
            WHERE pid = :pid
        """)

        result = await self._db.execute(sql,{"pid":pid})

        ## may need to loop to get results
        return result.scalar_one_or_none()

    async def get_parcel_information(self,pid:ParcelIdStr) -> ParcelMetadata | None:
        sql = text("""
            SELECT
                p.parcel_id,
                p.id,
                p.address,
                z.zone_code,
                c.description AS zone_description,
                z.ordinance_number,
                ST_Area(ST_Transform(p.geom, CAST(:srid AS integer))) AS lot_area_sqft,
                ov.overlays,
                am.adopted_date, am.from_zone, am.to_zone, am.has_proffer
            FROM parcels p
            JOIN LATERAL (
                SELECT zn.zone_code, zn.ordinance_number
                FROM zoning zn
                WHERE ST_Intersects(zn.geom, ST_PointOnSurface(p.geom))
                ORDER BY ST_Area(ST_Intersection(zn.geom, p.geom)) DESC
                LIMIT 1
            ) z ON true
            LEFT JOIN zoning_land_use_codes c ON c.code = z.zone_code
            LEFT JOIN LATERAL (
                SELECT a.adopted_date, a.from_zone, a.to_zone, a.has_proffer
                FROM zoning_map_amendments a
                WHERE a.ordinance_number = z.ordinance_number
                ORDER BY a.adopted_date DESC
                LIMIT 1
            ) am ON true
            LEFT JOIN LATERAL (
                SELECT COALESCE(
                    json_agg(json_build_object('layer', layer, 'name', name, 'overlap_pct', round(pct::numeric, 1))
                            ORDER BY pct DESC), '[]'::json) AS overlays
                FROM (
                    SELECT 'height' AS layer, h.name,
                        100 * ST_Area(ST_Intersection(h.geom, p.geom)) / ST_Area(p.geom) AS pct
                    FROM height_districts h WHERE ST_Intersects(h.geom, p.geom)
                    UNION ALL
                    SELECT 'historic', h.name,
                        100 * ST_Area(ST_Intersection(h.geom, p.geom)) / ST_Area(p.geom)
                    FROM historic_districts h WHERE ST_Intersects(h.geom, p.geom)
                    UNION ALL
                    SELECT 'parking', k.name,
                        100 * ST_Area(ST_Intersection(k.geom, p.geom)) / ST_Area(p.geom)
                    FROM parking_districts k WHERE ST_Intersects(k.geom, p.geom)
                ) x
                WHERE pct > 1
            ) ov ON true
            WHERE p.pid = :pid
            """)

        result = await self._db.execute(sql, {"pid": pid, "srid": settings.srid})
        row = result.mappings().first()   # None if no parcel -> raise NotFoundError

        return ParcelMetadata.model_validate(row) if row is not None else None

    async def get_sections(self, tags: list[str], ordinance_version: str) -> list[OrdinanceSectionRead]:
        sql = text("""
                    SELECT *
                    FROM ordinance_sections
                    WHERE applies_to.overlap(:tags)
                    AND ordinance_version = :ordinance_version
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
        params = {"tags":tags, "ordinance_version":ordinance_version}
        rows = await self._db.execute(sql,params)
        result = rows.scalar_one_or_none()
        return [OrdinanceSectionRead.model_validate(r, from_attributes=True) for r in result]

    async def upsert_many(self, items: list[OrdinanceSectionIn]) -> None:
        stmt = insert(OrdinanceSection).values([i.model_dump() for i in items])
        stmt = stmt.on_conflict_do_update(
            index_elements=["number", "ordinance_version"],
            set_={c: getattr(stmt.excluded, c) for c in ("title", "article", "text", "applies_to", "source_url")},
        )

        await self._db.execute(stmt)
    
    async def get_parcel_facts(self):
        """Return computed facts for a parcel, or None if the parcel doesn't exist."""

        # sql = text(
        #         f"""
        #         SELECT p.id AS parcel_id,
        #             p.address AS address,  -- TODO confirm column name
        #             ST_Area(ST_Transform(p.geom, {AREA_SRID})) AS lot_area_sqft
        #         FROM parcels p
        #         WHERE p.id = :parcel_id
        #         """
        #     )
                # Zone is resolved from the parcel's representative point, which guarantees
        # exactly one polygon and avoids the straddling ambiguity for the base zone.
        ZONE_SQL = text(
            """
            SELECT z.zone_code,
                c.description AS zone_description,
                z.ordinance_number,
                a.adopted_date,
                a.from_zone,
                a.to_zone,
                COALESCE(a.has_proffer, false) AS has_proffer
            FROM parcels p
            JOIN zoning z
            ON ST_Intersects(z.geom, ST_PointOnSurface(p.geom))
            LEFT JOIN zoning_land_use_codes c ON c.code = z.zone_code
            LEFT JOIN zoning_map_amendments a ON a.ordinance_number = z.ordinance_number
            WHERE p.id = :parcel_id
            LIMIT 1
            """
        )
        # parcel = (
        #     (await session.execute(PARCEL_SQL, {"parcel_id": parcel_id}))
        #     .mappings()
        #     .first()
        # )
        # if parcel is None:
        #     return None

        # zone = (
        #     (await session.execute(ZONE_SQL, {"parcel_id": parcel_id})).mappings().first()
        # )

        # overlays: list[OverlayMatch] = []
        # for layer, (table, name_col) in LAYER_TABLES.items():
        #     rows = (
        #         (
        #             await session.execute(
        #                 _overlay_sql(table, name_col), {"parcel_id": parcel_id}
        #             )
        #         )
        #         .mappings()
        #         .all()
        #     )
        #     for r in rows:
        #         pct = float(r["overlap_pct"] or 0)
        #         if pct < MIN_OVERLAP_PCT:
        #             continue
        #         overlays.append(
        #             OverlayMatch(layer=layer, name=r["name"], overlap_pct=round(min(pct, 100.0), 1))
        #         )

        # rezoning = None
        # if zone and zone["ordinance_number"] is not None:
        #     rezoning = RezoningInfo(
        #         ordinance_number=zone["ordinance_number"],
        #         adopted_date=zone["adopted_date"],
        #         from_zone=zone["from_zone"],
        #         to_zone=zone["to_zone"],
        #         has_proffer=zone["has_proffer"],
        #     )

        # return ParcelFacts(
        #     parcel_id=parcel["parcel_id"],
        #     address=parcel["address"],
        #     zone_code=zone["zone_code"] if zone else None,
        #     zone_description=zone["zone_description"] if zone else None,
        #     lot_area_sqft=round(float(parcel["lot_area_sqft"]), 1)
        #     if parcel["lot_area_sqft"] is not None
        #     else None,
        #     overlays=overlays,
        #     rezoning=rezoning,
        # )

   

def _overlay_sql(table: str, name_col: str):
    # NOTE: assumes layer geometries are valid (run ST_MakeValid at load time),
    # otherwise ST_Intersection can raise a topology exception.
    return text(
        f"""
        SELECT l.{name_col} AS name,
               100.0 * ST_Area(ST_Intersection(l.geom, p.geom))
                     / NULLIF(ST_Area(p.geom), 0) AS overlap_pct
        FROM parcels p
        JOIN {table} l ON ST_Intersects(l.geom, p.geom)
        WHERE p.id = :parcel_id
        ORDER BY overlap_pct DESC
        """
    )
        