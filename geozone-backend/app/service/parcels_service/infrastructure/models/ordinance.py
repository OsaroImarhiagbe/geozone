from datetime import datetime, timezone

from sqlalchemy import DateTime, Index, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.db.base_models.base import Base # adjust to your declarative base


class OrdinanceSection(Base):
    """One row per zoning code section. `applies_to` holds tags like "zone:R-8", "overlay:historic"."""

    __tablename__ = "ordinance_sections"
    __table_args__ = (
        UniqueConstraint("number", "ordinance_version"),
        Index("ix_ordinance_sections_applies_to", "applies_to", postgresql_using="gin"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    number: Mapped[str] = mapped_column(String(32))
    title: Mapped[str] = mapped_column(String(255))
    article: Mapped[str | None] = mapped_column(String(64))
    text: Mapped[str] = mapped_column(Text)
    applies_to: Mapped[list[str]] = mapped_column(ARRAY(String))
    source_url: Mapped[str | None] = mapped_column(String(512))
    ordinance_version: Mapped[str] = mapped_column(String(32))
    retrieved_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )