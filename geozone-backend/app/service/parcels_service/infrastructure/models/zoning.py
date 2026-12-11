from datetime import datetime
from uuid import UUID
from sqlalchemy import (
    DateTime, 
    String, 
    func, 
    Float,
    text,
    Integer,
    ForeignKey
)
from sqlalchemy.orm import Mapped, mapped_column
from geoalchemy2 import Geometry
from app.infrastructure.db.base_models.base import Base

from app.core.config import Settings

settings = Settings()

class Zoning(Base):

    __tablename__ = "zoning"

    id:Mapped[UUID] = mapped_column(
        primary_key=True,
        index=True,
        server_default=text('gen_random_uuid()'),
        doc="id of the zoning",
        comment="id of the zoning"
    )
    fid:Mapped[int] = mapped_column(
        Integer,
        nullable=True,
        doc="fid of the zone",
        comment="fid of the zone"
    )
    ordinance:Mapped[str] = mapped_column(
        String(50),
        ForeignKey("zoning_map_amendments.ordinance_number"),
        nullable=True,
        unique=False,
        doc="ordinance number of the zone",
        comment="ordinance number of the zone"
    )

    zone_code:Mapped[str] = mapped_column(
        String(100),
        nullable=True,
        doc="zone code",
        comment="zone code"
    )
    amendment:Mapped[str] = mapped_column(
        String(100),
        nullable=True,
        doc="amendment for the zone",
        comment="amendemnt for the zone"
    )

    shape_area:Mapped[float] = mapped_column(
        Float, 
        nullable=True,
        doc="polygon shape area",
        comment="polygon shape area")

    shape_length:Mapped[float] = mapped_column(
        Float, 
        nullable=True,
        doc="polygon shape length",
        comment="polygon shape length"
    )
    geometry:Mapped[Geometry] = mapped_column(
            Geometry(geometry_type="MULTIPOLYGON", srid=settings.srid),
            doc="polygon geometry",
            comment="polygon geometry"
    )

    created_at:Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        server_default=func.now(),
        doc="Create At",
        comment="When the user was first created")

    updated_at:Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        server_onupdate=func.now(),
        doc="Updated At",
        comment="When the user was updated")

    last_synced:Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        server_onupdate=func.now(),
        doc="Last synced data",
        comment="last synced data")
