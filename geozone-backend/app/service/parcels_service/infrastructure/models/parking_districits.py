from datetime import datetime
from pathlib import Path

from sqlalchemy import (
    String,
    DateTime,
    func,
    text,
    Text,
    Integer,
    Float
)

from sqlalchemy.orm import Mapped, mapped_column
from app.infrastructure.db.base_models.base import Base

from geoalchemy2 import Geometry

from uuid import UUID

from app.core.config import Settings

settings = Settings()

class ParkingDistricts(Base):
    """
    Lookup table: one row per zone code and its description.

    The zoning polygon layer references this by code
    (zoning.zone_code -> zoning_land_use_codes.zoning), many-to-one.
    """

    __tablename__ = "parking_districts"

    # Natural primary key: the zone code itself (e.g. "R-8", "CRMU-L")
    id:Mapped[UUID] = mapped_column(
        primary_key=True,
        index=True,
        nullable=False,
        server_default=text('gen_random_uuid()'),
        doc="database generated id of the parking district",
        comment="uuid type, database generated id"
    )
    ogc_fid:Mapped[int] = mapped_column(
        Integer,
        nullable=True,
        doc="ogc id of the parking district",
        comment="ogc fid of the parking district"
    )
    fid:Mapped[int] = mapped_column(
        Integer,
        nullable=True,
        doc="fid of the parking district",
        comment="fid of the parking district"
    )
    zone_park: Mapped[str] = mapped_column(
        Text,
        nullable=True,
        doc="zone park",
        comment="zone park"
    )
    zone_park_1: Mapped[int] = mapped_column(
        Integer, 
        nullable=True,
        doc="zone park",
        comment="zone park"
    )
    shape_area:Mapped[float] = mapped_column(
        Float, 
        nullable=True,
        doc="polygon shape area",
        comment="polygon shape area"
    )
    shape_len:Mapped[float] = mapped_column(
        Float, 
        nullable=True,
        doc="polygon shape length",
        comment="polygon shape length"
    )
    shape__area:Mapped[float] = mapped_column(
        Float, 
        nullable=True,
        doc="polygon shape area",
        comment="polygon shape area"
    )
    shape__length:Mapped[float] = mapped_column(
        Float, 
        nullable=True,
        doc="polygon shape length",
        comment="polygon shape length"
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