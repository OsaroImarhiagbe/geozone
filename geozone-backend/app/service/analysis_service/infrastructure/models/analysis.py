from datetime import datetime
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, String, UniqueConstraint, func, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.db.base_models.base import Base


class Analysis(Base):
    """
    One stored analysis per (parcel, prompt version, ordinance version).

    The same three-part key (plus the parcel id) builds the Redis cache key, so bumping a
    version leaves old rows behind and serves a fresh analysis instead of stale text.
    The analysis describes the parcel, not the user, so it is shared and not user-scoped.
    Only successful analyses are stored: `insufficient_data` results are never persisted.
    """

    __tablename__ = "analysis"
    __table_args__ = (
        UniqueConstraint(
            "parcel_id",
            "prompt_version",
            "ordinance_version",
            name="uq_analysis_parcel_versions",  # the upsert targets this constraint
        ),
    )

    id: Mapped[UUID] = mapped_column(
        primary_key=True,
        server_default=text("gen_random_uuid()"),
        doc="id of the analysis",
        comment="id of the analysis"
    )
    parcel_id: Mapped[UUID] = mapped_column(
        ForeignKey("parcels.parcel_id", ondelete="CASCADE"),
        nullable=False,
        doc="parcel id that analysis reference",
        comment="parcel id that analysis reference"
    )  # indexed by the unique constraint above, which leads with parcel_id

    # Version key
    prompt_version: Mapped[str] = mapped_column(
        String(32), 
        nullable=False,
        doc="prompt version",
        comment="prompt version"
    )
    ordinance_version: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        doc="ordinance version",
        comment="ordinance version"
    )

    # Generation info
    model: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False)  # "ok" today
    usage: Mapped[dict] = mapped_column(JSONB,nullable=True)  # {"input": n, "output": n}, for cost tracking

    # Payload, stored as the validated Pydantic dumps
    facts: Mapped[dict] = mapped_column(JSONB, nullable=False)
    flags: Mapped[list] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))
    analysis: Mapped[dict] = mapped_column(JSONB,nullable=True)  # AnalysisContent

    generated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )