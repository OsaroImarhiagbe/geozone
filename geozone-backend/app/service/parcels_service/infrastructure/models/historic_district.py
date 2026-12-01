
from geoalchemy2 import Geometry 
from sqlalchemy import (
    Float, 
    String, 
    func, 
    DateTime,
    text,
    Integer
    )
from sqlalchemy.orm import Mapped, mapped_column

from uuid import UUID
from app.infrastructure.db.base_models.base import Base

from app.core.config import Settings

from datetime import datetime
# SRID of the table. MUST match the SRID of the parcels table and the other
# layer tables so ST_Intersects between them is valid and uses the spatial index.
# SRID = 4326  # TODO: set to parcels' SRID (e.g. 2283 if parcels are Virginia North ftUS)

# # GeoJSON from ArcGIS exports is WGS84 unless the file says otherwise.
# SOURCE_SRID = 4326

settings = Settings()

class HistoricDistrict(Base):
    """Historic district polygons from the City of Alexandria open data layer."""

    __tablename__ = "historic_districts"

    id: Mapped[UUID] = mapped_column(
        primary_key=True,
        index=True,
        server_default=text("gen_random_uuid()"),
        doc="id of the historic district",
        comment="id of the historic district"
    )
    fid:Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        doc="fid of the historic district",
        comment="fid of the historici district"
    
    )
    # Source field is "Hist_dist_"; stored without the trailing underscore.
    hist_dist: Mapped[str] = mapped_column(
        String(128), 
        nullable=True,
        doc="historic district name",
        comment="historic district name"
    )

    # In the SOURCE data's units, not necessarily the table's SRID. Don't use
    # these for calculations; use ST_Area on the geometry instead.
    shape_area: Mapped[float] = mapped_column(
        Float, 
        nullable=True,
        doc="historic district shape area",
        comment="historic district shape area"
    )
    shape_length: Mapped[float] = mapped_column(
        Float, 
        nullable=True,
        doc="historic district shape length",
        comment="historic distirct shape length"

    )

    # MultiPolygon for a uniform type (the loader casts with ST_Multi).
    # spatial_index=True (the default) creates the GiST index.
    geometry: Mapped[Geometry] = mapped_column(
        Geometry(geometry_type="MULTIPOLYGON", srid=settings.srid, spatial_index=True),
        nullable=False,
        doc="geometry of historic district",
        comment="geometry of historic district"
    )
    create_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(), 
        doc="create at timestamp"
    )
        
    updated_at:Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        doc="update at timestamp")
    last_synced:Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        server_onupdate=func.now(),
        doc="Last Login",
        comment="User's last login attempt")