import json

from datetime import datetime

from geoalchemy2 import Geometry, WKBElement
from sqlalchemy import BigInteger, Float, String, Text,func,DATETIME

from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.db.base_models.base import Base

# SRID of the table. MUST match the SRID of the parcels table so that
# ST_Intersects between them is valid and can use the spatial index.
SRID = 4326  # TODO: set to parcels' SRID (e.g. 2283 if parcels are Virginia North ftUS)

# GeoJSON from ArcGIS exports is WGS84 unless the file says otherwise.
SOURCE_SRID = 4326


class HeightDistrict(Base):
    """Height district polygons from the City of Alexandria open data layer."""

    __tablename__ = "height_districts"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)

    height_dis: Mapped[str | None] = mapped_column(String(64), nullable=True)
    comments: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Carried over from the source file. These are in the SOURCE data's units,
    # not necessarily the table's SRID, so don't use them for calculations;
    # use ST_Area on the geometry instead.
    shape_area: Mapped[float | None] = mapped_column(Float, nullable=True)
    shape_length: Mapped[float | None] = mapped_column(Float, nullable=True)

    # MultiPolygon for a uniform type (the loader casts with ST_Multi).
    # spatial_index=True (the default) creates the GiST index.
    geom: Mapped[WKBElement] = mapped_column(
        Geometry(geometry_type="MULTIPOLYGON", srid=SRID, spatial_index=True),
        nullable=False,
    )
    create_at: Mapped[datetime] = mapped_column(DATETIME(timezone=True),server_default=func.now(), doc="create at timestamp")
            
    updated_at:Mapped[datetime] = mapped_column(DATETIME(timezone=True),server_default=func.now(),doc="update at timestamp")