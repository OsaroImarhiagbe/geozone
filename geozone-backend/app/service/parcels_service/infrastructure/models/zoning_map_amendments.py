# app/models/zoning_map_amendments.py
from datetime import date

from sqlalchemy import BigInteger, Boolean, Date, Integer, String, Text, func, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.db.base_models.base import Base

from datetime import datetime

class ZoningMapAmendment(Base):
    """
    One row per entry in Appendix A of the Zoning Ordinance: a City Council
    ordinance that rezoned a property from one zone to another.

    Referenced by the zoning polygon layer through its `ordinance` value.
    """

    __tablename__ = "zoning_map_amendments"

    # Surrogate key: one ordinance can rezone several properties, so the
    # ordinance number alone may repeat across rows.
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)

    ordinance_number: Mapped[int] = mapped_column(Integer, nullable=False, index=True)

    # Date the ordinance was adopted (the "date" column in the appendix)
    adopted_date: Mapped[datetime] = mapped_column(DateTime, nullable=True)

    # Tax map / parcel number or address text, as written in the appendix
    property_description: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Zone codes before and after the amendment, e.g. "CD" -> "CRMU-L"
    from_zone: Mapped[str] = mapped_column(String(64), nullable=True)
    to_zone: Mapped[str] = mapped_column(String(64), nullable=True)

    # True when the appendix entry says "with proffer". Drives the PROFFER flag
    # in the AI context builder.
    has_proffer: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=False)

    create_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),server_default=func.now(), doc="create at timestamp")

    updated_at:Mapped[datetime] = mapped_column(DateTime(timezone=True),server_default=func.now(),doc="update at timestamp")

    last_synced:Mapped[datetime] = mapped_column(DateTime(timezone=True),server_default=func.now(),server_onupdate=func.now(),doc="Last Login",comment="User's last login attempt")