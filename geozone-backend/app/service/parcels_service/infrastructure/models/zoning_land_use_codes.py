from datetime import datetime
from pathlib import Path

from sqlalchemy import String, Text,DATETIME,func

from sqlalchemy.orm import Mapped, mapped_column
from app.infrastructure.db.base_models.base import Base



class ZoningLandUseCode(Base):
    """
    Lookup table: one row per zone code and its description.

    The zoning polygon layer references this by code
    (zoning.zone_code -> zoning_land_use_codes.zoning), many-to-one.
    """

    __tablename__ = "zoning_land_use_codes"

    # Natural primary key: the zone code itself (e.g. "R-8", "CRMU-L")
    zoning: Mapped[str] = mapped_column(String(64), primary_key=True)
    zone_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    create_at: Mapped[datetime] = mapped_column(DATETIME(timezone=True),server_default=func.now(), doc="create at timestamp")
    
    updated_at:Mapped[datetime] = mapped_column(DATETIME(timezone=True),server_default=func.now(),doc="update at timestamp")