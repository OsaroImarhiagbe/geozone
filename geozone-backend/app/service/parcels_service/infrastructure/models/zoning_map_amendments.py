
from sqlalchemy import (
    text,
    Integer, 
    String,
    func, 
    DateTime
)
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.db.base_models.base import Base

from datetime import datetime

from uuid import UUID

class ZoningMapAmendment(Base):
    """
    One row per entry in Appendix A of the Zoning Ordinance: a City Council
    ordinance that rezoned a property from one zone to another.

    Referenced by the zoning polygon layer through its `ordinance` value.
    """

    __tablename__ = "zoning_map_amendments"

    # Surrogate key: one ordinance can rezone several properties, so the
    # ordinance number alone may repeat across rows.
    id: Mapped[UUID] = mapped_column(
        primary_key=True,
        index=True,
        server_default=text("gen_random_uuid()"),
        doc="id of the zoning map amendement",
        comment="id of the zoning map amendment"
    )

    ordinance_number: Mapped[int] = mapped_column(
        Integer, 
        nullable=False, 
        index=True,
        doc="ordinance number of the zone",
        comment="ordinance number of the zone"
    )

    # Date the ordinance was adopted (the "date" column in the appendix)
    adopted_date: Mapped[datetime] = mapped_column(
        DateTime, 
        nullable=True,
        doc='when the ordinance for that zone was adopted',
        comment="when the ordinance for that zone was adopted"
    )

    # Tax map / parcel number or address text, as written in the appendix
    property_description: Mapped[str] = mapped_column(
        String(100), 
        nullable=True,
        doc="zone description",
        comment="zone description"
    )

    # Zone codes before and after the amendment, e.g. "CD" -> "CRMU-L"
    from_zone: Mapped[str] = mapped_column(
        String(64), 
        nullable=True,
        doc="what the zone code was before",
        comment="What the zone code was before"
    )
    to_zone: Mapped[str] = mapped_column(
        String(64), 
        nullable=True,
        doc="what the zone code was changed to",
        comment="what the zone code was changed to"
    )

    # True when the appendix entry says "with proffer". Drives the PROFFER flag
    # in the AI context builder.
    # has_proffer: Mapped[bool] = mapped_column(
    #     Boolean, 
    #     nullable=False, 
    #     server_default=False
    # )

    create_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(), 
        doc="create at timestamp",
        comment="created at timestamp"
    )

    updated_at:Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        doc="update at timestamp",
        comment="updated at timestamp"
    )

    last_synced:Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        server_onupdate=func.now(),
        doc="when data was lasy synced in database",
        comment="when data was last synced in database"
    )