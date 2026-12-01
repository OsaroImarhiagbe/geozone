

from datetime import datetime

from geoalchemy2 import Geometry
from sqlalchemy import (
    text,
    Float, 
    String,
    func,
    DateTime,
    Integer
)

from uuid import UUID

from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.db.base_models.base import Base

from app.core.config import Settings

settings = Settings()
# SRID of the table. MUST match the SRID of the parcels table so that
# ST_Intersects between them is valid and can use the spatial index.
# SRID = 4326  # TODO: set to parcels' SRID (e.g. 2283 if parcels are Virginia North ftUS)

# GeoJSON from ArcGIS exports is WGS84 unless the file says otherwise.
# SOURCE_SRID = 4326


class HeightDistrict(Base):
    """Height district polygons from the City of Alexandria open data layer."""

    __tablename__ = "height_districts"

    id: Mapped[UUID] = mapped_column(
        primary_key=True,
        index=True,
        server_default=text("gen_random_uuid()"),
        doc="id of the height district",
        comment="id of the height district"
    )
    fid:Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        doc="fid of the heights district",
        comment="fid of the heights district"

    )

    height_dis: Mapped[str] = mapped_column(
        String(64),
        nullable=True,
        doc="height district name",
        comment="height district name"
    )
    comments: Mapped[str] = mapped_column(
        String(100), 
        nullable=True,
        doc="comments of the historic district",
        comment="comments of the historic district"
    )

    # Carried over from the source file. These are in the SOURCE data's units,
    # not necessarily the table's SRID, so don't use them for calculations;
    # use ST_Area on the geometry instead.
    shape_area: Mapped[float] = mapped_column(
        Float, 
        nullable=True
    )
    shape_length: Mapped[float] = mapped_column(
        Float,
        nullable=True
    )

    # MultiPolygon for a uniform type (the loader casts with ST_Multi).
    # spatial_index=True (the default) creates the GiST index.
    geometry: Mapped[Geometry] = mapped_column(
        Geometry(geometry_type="MULTIPOLYGON", srid=settings.srid, spatial_index=True),
        comment="heights district polygon geometry"
    )
    create_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(), 
        doc="create at timestamp"
    )
            
    updated_at:Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        doc="update at timestamp"
    )

    last_synced:Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        server_onupdate=func.now(),
        doc="Last Login",
        comment="User's last login attempt"
    )