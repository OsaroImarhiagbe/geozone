from datetime import datetime

from sqlalchemy import (DateTime, Index, String, UniqueConstraint, text, func)
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from uuid import UUID
from app.infrastructure.db.base_models.base import Base # adjust to your declarative base


class OrdinanceSection(Base):
    """One row per zoning code section. `applies_to` holds tags like "zone:R-8", "overlay:historic"."""

    __tablename__ = "ordinance_sections"
    __table_args__ = (
        UniqueConstraint("number", "ordinance_version"),
        Index("ix_ordinance_sections_applies_to", "applies_to", postgresql_using="gin"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True,index=True,server_default=text("gen_random_uuid()"))
    number: Mapped[str] = mapped_column(String(32),nullable=True)
    title: Mapped[str] = mapped_column(String(255),nullable=True)
    article: Mapped[str] = mapped_column(String(64),nullable=True)
    text: Mapped[str] = mapped_column(String(100),nullable=True)
    applies_to: Mapped[list[str]] = mapped_column(ARRAY(String),nullable=True)
    source_url: Mapped[str] = mapped_column(String(512),nullable=True)
    ordinance_version: Mapped[str] = mapped_column(String(32),nullable=True)
    retrieved_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )