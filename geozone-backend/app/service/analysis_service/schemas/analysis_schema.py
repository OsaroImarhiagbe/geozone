"""
Pydantic schemas for the GeoZone AI analysis feature.

Design rule: the LLM only ever produces `AnalysisContent`. Everything else
(facts, flags, meta) is computed by our code, so the model can't alter it.
"""
from uuid import UUID


from app.service.parcels_service.schemas.parcel_schema import ParcelIdStr,ParcelFacts

from dataclasses import dataclass

from datetime import date
from typing import Literal
from pydantic import BaseModel, Field, model_validator

from pydantic import BaseModel

PROMPT_VERSION = "v1"  # bump when the prompt changes; include it in the Redis cache key

@dataclass(frozen=True)
class AnalysisPrompt:
    system: str
    messages: list[dict]
    version: str = PROMPT_VERSION



class AnalysisRequest(BaseModel):
    parcel_id: UUID
    pid: ParcelIdStr
    address: str
    zone_code: str
    land_desc: str
    land_sf:str





class Citation(BaseModel):
    id: str                      # "c1", "c2"...
    section: str                 # must match a retrieved ordinance section number
    quote: str | None = None     # short supporting excerpt, optional

class Standard(BaseModel):
    label: str                   # "Maximum height"
    value: str                   # "50 ft"
    explanation: str             # one plain-language sentence
    citation_ids: list[str] = Field(min_length=1)

class UseGroup(BaseModel):
    use: str                     # "Single-unit dwelling"
    note: str | None = None
    citation_ids: list[str] = Field(min_length=1)

class OverlayEffect(BaseModel):
    overlay: Literal["height_district", "historic_district", "parking_district"]
    name: str
    what_it_means: str
    citation_ids: list[str] = []

class AnalysisContent(BaseModel):  # LLM-authored
    summary: str
    permitted_uses: list[UseGroup] = []
    conditional_uses: list[UseGroup] = []     # needs special use permit
    prohibited_uses: list[UseGroup] = []
    development_standards: list[Standard] = []
    overlay_effects: list[OverlayEffect] = []
    zoning_history: str | None = None
    next_steps: list[str]
    open_questions: list[str] = []
    confidence: Literal["high", "medium", "low"]
    citations: list[Citation]

    @model_validator(mode="after")
    def citations_resolve(self):
        known = {c.id for c in self.citations}
        refs = [
            cid
            for group in (self.permitted_uses, self.conditional_uses, self.prohibited_uses,
                          self.development_standards, self.overlay_effects)
            for item in group for cid in item.citation_ids
        ]
        missing = set(refs) - known
        if missing:
            raise ValueError(f"unknown citation ids: {missing}")
        return self

class ParcelFacts(BaseModel):  # deterministic, from SQL
    parcel_id: str
    address: str | None
    zone_code: str
    zone_description: str | None
    lot_area_sqft: float
    height_district: str | None
    historic_district: str | None
    parking_district: str | None
    last_amendment: dict | None  # {adopted_date, from_zone, to_zone, has_proffer}

class AnalysisResponse(BaseModel):
    facts: ParcelFacts
    analysis: AnalysisContent
    prompt_version: str
    generated_at: str


class Analysis(BaseModel):
    prompt:AnalysisPrompt | None = None

