from datetime import datetime
from pathlib import Path

from sqlalchemy import (
    String,
    DateTime,
    func,
    text,
    Integer
)

from sqlalchemy.orm import Mapped, mapped_column
from app.infrastructure.db.base_models.base import Base

from geoalchemy2 import Geometry

from uuid import UUID

from app.core.config import Settings

settings = Settings()

class ZoningLandUseCode(Base):
    """
    Lookup table: one row per zone code and its description.

    The zoning polygon layer references this by code
    (zoning.zone_code -> zoning_land_use_codes.zoning), many-to-one.
    """

    __tablename__ = "zoning_land_use_codes"

    # Natural primary key: the zone code itself (e.g. "R-8", "CRMU-L")
    id:Mapped[UUID] = mapped_column(
        primary_key=True,
        index=True,
        nullable=False,
        server_default=text('gen_random_uuid()'),
        doc="id of the zone land use codes",
        comment="id of the zone land use codes"
    )
    fid:Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        doc="fid of the zone land use code",
        comment="fid of the zone land use code"

    )
    zone_code: Mapped[str] = mapped_column(
        String(64),
        nullable=True,
        unique=False,
        doc="the zone code",
        comment="the zone code"
    )

    zone_description: Mapped[str] = mapped_column(
        String(100), 
        nullable=True,
        doc="description of the zone",
        comment="description of the zone"
    )
    geometry:Mapped[Geometry] = mapped_column(
        Geometry(geometry_type="MULTIPOLYGON", srid=settings.srid),
        nullable=True,
        doc="polygon geometry",
        comment="polygon geometry"
    )
    create_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(), 
        doc="create at timestamp",
        comment="when the data was created"
    )
    
    updated_at:Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        doc="update at timestamp",
        comment="when the data was updated"
    )

    last_synced:Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        server_onupdate=func.now(),
        doc="when the data was last synced",
        comment="when the data was last synced"
    )
