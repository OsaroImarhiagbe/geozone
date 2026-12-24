"""Analysis schemas. Merge into your existing schema file (keep your AnalysisRequest)."""
import json
from dataclasses import dataclass
from datetime import date, datetime
from typing import Any, Literal, Mapping, NamedTuple

from pydantic import BaseModel, Field
from app.service.parcels_service.schemas.parcel_schema import OverlayMatch
from uuid import UUID

from app.service.parcels_service.schemas.parcel_schema import ParcelIdStr

DISCLAIMER = (
    "Informational only, not legal advice. Confirm with the City of Alexandria "
    "Planning & Zoning department before making decisions."
)

class AnalysisRequest(BaseModel):
    parcel_id: UUID

class AnalysisPrompt(BaseModel):  # already in your schema file, keep yours
    system: str
    messages: list[dict]


# --------------------------- ordinance text ---------------------------
class OrdinanceSectionRead(BaseModel):
    number: str  # exactly as printed, e.g. "3-1402"
    title: str
    text: str
    source_url: str | None = None


class OrdinanceSectionIn(OrdinanceSectionRead):
    article: str | None = None
    applies_to: list[str]  # tags: "zone:R-8", "overlay:historic"
    ordinance_version: str


# --------------------------- facts (SQL, never the LLM) ---------------------------
# class Overlay(BaseModel):
#     layer: Literal["height", "historic", "parking"]
#     name: str
#     overlap_pct: float


class Rezoning(BaseModel):
    adopted_date: date
    from_zone: str | None = None
    to_zone: str | None = None
    has_proffer: bool = False


class ParcelFacts(BaseModel):
    parcel_id: str
    address: str | None
    zone_code: str
    zone_description: str | None
    lot_area_sqft: float
    overlays: list[OverlayMatch] = Field(default_factory=list)
    rezoning: Rezoning | None = None

    @classmethod
    def from_row(cls, row: Mapping[str, Any]) -> "ParcelFacts":
        """Build facts from the parcel SQL row (the version that returns `overlays` as JSON)."""
        overlays = row.overlays
        if isinstance(overlays, str):  # asyncpg returns json_agg as text
            overlays = json.loads(overlays)
        rezoning = None
        if row.adopted_date:
            rezoning = Rezoning(
                adopted_date=row.adopted_date,
                from_zone=row.from_zone,
                to_zone=row.to_zone,
                has_proffer=None,
            )
        return cls(
            parcel_id=str(row.parcel_id),
            address=row.address,
            zone_code=row.zone_code,
            zone_description=row.zone_description,
            lot_area_sqft=row.lot_area_sqft,
            overlays=overlays or [],
            rezoning=rezoning,
        )

# bool(row.has_proffer)
# --------------------------- flags (deterministic) ---------------------------
class Flag(BaseModel):
    code: str
    severity: Literal["info", "warning"]
    message: str


# --------------------------- LLM output (the forced tool's input schema) ---------------------------
class Citation(BaseModel):
    id: str  # "c1", "c2"...
    section: str  # must match a retrieved section number
    title: str | None = None  # overwritten from our own data during grounding


class UseItem(BaseModel):
    use: str
    note: str | None = None
    citation_ids: list[str] = Field(default_factory=list)


class Uses(BaseModel):
    permitted: list[UseItem] = Field(default_factory=list)
    conditional: list[UseItem] = Field(default_factory=list)  # needs a special use permit
    prohibited: list[UseItem] = Field(default_factory=list)


class Standard(BaseModel):
    label: str  # "Maximum height"
    value: str  # "50 ft", copied from the ordinance text
    explanation: str
    citation_ids: list[str] = Field(default_factory=list)


class Constraint(BaseModel):
    title: str
    detail: str
    citation_ids: list[str] = Field(default_factory=list)


class NextStep(BaseModel):
    action: str
    reason: str


class AnalysisContent(BaseModel):
    summary: str
    uses: Uses
    development_standards: list[Standard] = Field(default_factory=list)
    constraints: list[Constraint] = Field(default_factory=list)
    next_steps: list[NextStep]
    open_questions: list[str] = Field(default_factory=list)
    citations: list[Citation] = Field(default_factory=list)
    confidence: Literal["high", "medium", "low"]


# --------------------------- response envelope ---------------------------
class Meta(BaseModel):
    cached: bool = False
    generated_at: datetime
    model: str
    prompt_version: str
    ordinance_version: str


class AnalysisEnvelope(BaseModel):
    status: Literal["ok", "insufficient_data"]
    facts: ParcelFacts
    flags: list[Flag]
    analysis: AnalysisContent | None = None  # None when insufficient_data
    meta: Meta
    disclaimer: str = DISCLAIMER


# --------------------------- internal plumbing ---------------------------
class StreamEvent(NamedTuple):
    event: str
    data: BaseModel | dict


@dataclass
class AnalysisContext:
    facts: ParcelFacts
    flags: list[Flag]
    sections: dict[str, OrdinanceSectionRead]  # keyed by section number
    prompt: AnalysisPrompt


@dataclass
class PreparedAnalysis:
    envelope: AnalysisEnvelope | None = None  # cached / insufficient_data: nothing to generate
    context: AnalysisContext | None = None  # otherwise: what the stream needs

