from app.service.analysis_service.infrastructure.analysis_dal.postgresql.analysis_dal import AnalysisRepository
from app.service.parcels_service.service.parcels import ParcelsService
from app.service.analysis_service.infrastructure.ai_infrastructure.anthropic.anthropic_adapter import AnthropicAdapter

from app.service.parcels_service.schemas.parcel_schema import ParcelIdStr

from app.service.analysis_service.schemas.analysis_schema import AnalysisRequest


import logging


from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.service.analysis_service.infrastructure.analysis_dal.postgresql.analysis_dal import AnalysisRepository
from app.service.analysis_service.schemas.analysis_schema import (
    AnalysisResponse,
    Flag,
    ParcelFacts,
)

import json
from collections import Counter


# from app.ai.validator import ground_content

logger = logging.getLogger(__name__)


# class AnalysisGenerationError(Exception):
#     """The LLM step failed. The router maps this to a 502."""


class AnalysisService:
    """
        Analysis Serivce

        Orchestrates the full analysis flow:

        cache/DB hit? -> return
        build facts + flags (PostGIS)
        retrieve ordinance sections
        no sections?  -> insufficient_data (NOT cached, so it self-heals once text is loaded)
        LLM call -> schema-validated AnalysisContent
        ground against retrieved sections (drop unsupported claims)
        save (Postgres upsert + Redis) -> return
        """
    
    def __init__(
        self,
        repo:AnalysisRepository,
        parcel_service:ParcelsService,
    ):
        self.__repo = repo
        self.__parcel_service = parcel_service
        self.__ai = AnthropicAdapter

    async def generate_analysis_by_parcel_id(self,parcel:AnalysisRequest):
        """
        Service layer function makes external API call to Claude LLM API
        """
        # step 1: check if parcel_id is uuid format ( might be redunant?)
        if not UUID(parcel.parcel_id): # pydantic throws an error for invalid data stype, this check is redunant.
            return ValueError(f"{parcel.parcel_id} is not a valid format")
        # we can add a logger here

        # step 2: call parcel service to get the metrics of the parcel based on parcel id
        parcel_metric = await self.__parcel_service.get_parcel_metrics_and_facts(parcel_id=parcel.parcel_id)

        # step 3: Return ValueError id parcel metric is none
        if parcel_metric is None:
            raise ValueError('No metrics for this parcel')

        # step 4: Build the context for Claude LLM API
    



    # app/ai/context_builder.py
"""
Builds the factual context the LLM is grounded on.

Everything here is deterministic (PostGIS + SQL). The LLM never computes or
guesses these values; it only explains them.

ASSUMPTIONS to verify against your schema (marked TODO below):
  - parcels(id, geom, address)           -> address column name
  - zoning(zone_code, ordinance_number, geom)
  - zoning_land_use_codes(code, description)
  - zoning_map_amendments(ordinance_number, adopted_date, from_zone, to_zone, has_proffer)
  - overlay layer tables and their name columns (see LAYER_TABLES)
  - all geometries share one SRID
"""


# from app.ai.schemas import Flag, OverlayMatch, ParcelFacts, RezoningInfo

# # Ignore sliver overlaps from boundary noise (percent of the parcel's area)
# MIN_OVERLAP_PCT = 1.0

# # EPSG:2283 = NAD83 / Virginia North (ftUS). ST_Area on it returns square feet.
# AREA_SRID = 2283

# # layer key -> (table, name column). Hard-coded whitelist: these values are
# # interpolated into SQL, so they must never come from user input.
# LAYER_TABLES: dict[str, tuple[str, str]] = {
#     "height": ("height_districts", "district"),  # TODO confirm column name
#     "historic": ("historic_districts", "name"),  # TODO confirm column name
#     "parking": ("parking_districts", "name"),  # TODO confirm column name
#     "paid_parking": ("paid_parking_zones", "name"),  # TODO confirm column name
# }










# def build_flags(facts: ParcelFacts) -> list[Flag]:
#     """
#     Deterministic warnings. These are shown to the user even if the LLM call
#     fails or the model forgets to mention them. NO_ORDINANCE_TEXT is added by
#     the service when retrieval returns nothing, not here.
#     """
#     flags: list[Flag] = []

#     if facts.rezoning and facts.rezoning.has_proffer:
#         flags.append(
#             Flag(
#                 code="PROFFER",
#                 severity="warning",
#                 message=(
#                     "This parcel was rezoned with proffers. Additional binding conditions "
#                     "may apply that are not part of the base zone rules."
#                 ),
#             )
#         )

#     if facts.zone_code and facts.zone_code.upper().startswith("CDD"):
#         flags.append(
#             Flag(
#                 code="CDD",
#                 severity="warning",
#                 message=(
#                     "This parcel is in a Coordinated Development District. Site-specific "
#                     "approvals may override or add to the standard zone rules."
#                 ),
#             )
#         )

#     if any(o.layer == "historic" for o in facts.overlays):
#         flags.append(
#             Flag(
#                 code="HISTORIC_DISTRICT",
#                 severity="warning",
#                 message=(
#                     "This parcel is in a historic district. Exterior changes may require "
#                     "design review before permitting."
#                 ),
#             )
#         )

#     counts = Counter(o.layer for o in facts.overlays)
#     multi = sorted(layer for layer, n in counts.items() if n > 1)
#     if multi:
#         flags.append(
#             Flag(
#                 code="MULTI_DISTRICT",
#                 severity="info",
#                 message=(
#                     "This parcel spans more than one district in: "
#                     + ", ".join(multi)
#                     + ". Rules from each may apply."
#                 ),
#             )
#         )

#     return flags


# def render_prompt_context(facts: ParcelFacts, flags: list[Flag]) -> str:
#     """
#     Serialize facts + flags into the block that goes into the LLM prompt.
#     The wrapper text tells the model these values are authoritative.
#     """
#     payload = {
#         "parcel_facts": facts.model_dump(mode="json"),
#         "system_flags": [f.model_dump(mode="json") for f in flags],
#     }
#     return (
#         "The following parcel facts were computed from city GIS data. They are "
#         "authoritative. Do not change, recompute, or contradict them; explain them "
#         "using only the ordinance excerpts provided.\n\n"
#         + json.dumps(payload, indent=2, default=str)
#     )


# async def build_analysis_context(
#     session: AsyncSession, parcel_id: int
# ) -> tuple[ParcelFacts, list[Flag], str] | None:
#     """Convenience entry point for the service: facts, flags, and prompt block."""
#     facts = await build_parcel_facts(session, parcel_id)
#     if facts is None:
#         return None
#     flags = build_flags(facts)
#     return facts, flags, render_prompt_context(facts, flags)

    
    # async def analyze(self, parcel_id: int, persona: Persona) -> AnalysisResponse | None:
    #     """Return the analysis, or None if the parcel doesn't exist."""
    #     # 1. Redis -> Postgres
    #     cached = await get_analysis(
    #         self.session,
    #         self.redis,
    #         parcel_id=parcel_id,
    #         persona=persona,
    #         ordinance_version=self.cfg.ordinance_version,
    #         prompt_version=self.cfg.prompt_version,
    #     )
    #     if cached is not None:
    #         return cached

    #     # 2. Deterministic facts and flags
    #     ctx = await build_analysis_context(self.session, parcel_id)
    #     if ctx is None:
    #         return None
    #     facts, flags, context_block = ctx
    #     freshness = await self._data_freshness()

    #     # 3. Ordinance text
    #     sections = await retrieve_sections(self.session, facts, self.cfg)
    #     if not sections:
    #         logger.warning(
    #             "No ordinance text for parcel %s (zone=%s)", parcel_id, facts.zone_code
    #         )
    #         return self._insufficient(facts, flags, persona, freshness)

    #     # 4. LLM
    #     system, user = build_prompts(context_block, sections, persona)
    #     try:
    #         content = await self.llm.generate_analysis(system=system, user=user)
    #     except LLMError as exc:
    #         raise AnalysisGenerationError(str(exc)) from exc

    #     # 5. Grounding check
    #     content, dropped = ground_content(content, sections)
    #     if not content.citations:
    #         # Nothing survived verification: don't present ungrounded narrative
    #         logger.error("Parcel %s: no valid citations survived grounding", parcel_id)
    #         return self._insufficient(facts, flags, persona, freshness)

    #     status = "partial" if dropped else "ok"

    #     # 6. Persist (DB first, then Redis)
    #     response = self._build_response(
    #         status, facts, flags, content, persona, freshness
    #     )
    #     return await save_analysis(self.session, self.redis, response)
    
    # def _build_response(self,status: str,facts: ParcelFacts,flags: list[Flag],analysis: AnalysisContent | None,persona: Persona,freshness: list[DataFreshness],) -> AnalysisResponse:
    #     return AnalysisResponse(
    #         status=status,
    #         facts=facts,
    #         flags=flags,
    #         analysis=analysis,
    #         meta=AnalysisMeta(
    #             cached=False,
    #             generated_at=datetime.now(timezone.utc),
    #             persona=persona,
    #             model=self.cfg.model,
    #             prompt_version=self.cfg.prompt_version,
    #             ordinance_version=self.cfg.ordinance_version,
    #             data_freshness=freshness,
    #         ),
    #     )
    #     # ------------------------------------------------------------------
    # def _insufficient(self,facts: ParcelFacts,flags: list[Flag],persona: Persona,freshness: list[DataFreshness],) -> AnalysisResponse:
    #     flags = [
    #         *flags,
    #         Flag(
    #             code="NO_ORDINANCE_TEXT",
    #             severity="info",
    #             message=(
    #                 "We couldn't generate a reliable analysis for this parcel's zone. "
    #                 "The parcel details and warnings above are still accurate."
    #             ),
    #         ),
    #     ]
    #     return self._build_response(
    #         "insufficient_data", facts, flags, None, persona, freshness
    #     )


    # async def _data_freshness(self) -> list[DataFreshness]:
    #     rows = (
    #         (
    #             await self.session.execute(
    #                 text("SELECT dataset, source_updated_at FROM dataset_versions")
    #             )
    #         )
    #         .mappings()
    #         .all()
    #     )
    #     return [
    #         DataFreshness(dataset=r["dataset"], source_updated_at=r["source_updated_at"])
    #         for r in rows
    #     ]


    # app/ai/retriever.py
    # """
    # MVP retriever: exact key lookup, no embeddings.

    # Sections are fetched by the parcel's zone code and by the topics implied by its
    # overlays. Later you can add pgvector behind this same function for free-form
    # questions without touching the rest of the pipeline.

    # Assumed table (loaded offline by your ingestion script):

    #     CREATE TABLE ordinance_sections (
    #     id                bigserial PRIMARY KEY,
    #     ordinance_version text   NOT NULL,
    #     section_number    text   NOT NULL,
    #     title             text,
    #     text              text   NOT NULL,
    #     zone_codes        text[] NOT NULL DEFAULT '{}',  -- e.g. {'R-8','R-12'}
    #     topics            text[] NOT NULL DEFAULT '{}',  -- e.g. {'historic'}, {'height'}
    #     url               text,
    #     UNIQUE (ordinance_version, section_number)
    #     );
    #     CREATE INDEX ON ordinance_sections USING gin (zone_codes);
    #     CREATE INDEX ON ordinance_sections USING gin (topics);
    # """
    # import logging

    # from pydantic import BaseModel
    # from sqlalchemy import text
    # from sqlalchemy.ext.asyncio import AsyncSession

    # from app.ai.config import AIConfig
    # from app.ai.schemas import ParcelFacts

    # logger = logging.getLogger(__name__)

    # # overlay layer -> ordinance topic tag
    # OVERLAY_TOPICS = {
    #     "height": "height",
    #     "historic": "historic",
    #     "parking": "parking",
    #     "paid_parking": "parking",
    # }


    # class OrdinanceSection(BaseModel):
    #     section_number: str
    #     title: str | None = None
    #     text: str
    #     url: str | None = None


    # def normalize_zone(code: str | None) -> str | None:
    #     """Normalize so 'R-8 ' and 'r-8' match what ingestion stored.
    #     Extend this if your layer codes differ from the ordinance (e.g. 'OCM(50)')."""
    #     return code.strip().upper() if code else None


    # _SQL = text(
    #     """
    #     SELECT section_number, title, text, url,
    #         (zone_codes && CAST(:zones AS text[])) AS is_zone_match
    #     FROM ordinance_sections
    #     WHERE ordinance_version = :version
    #     AND (zone_codes && CAST(:zones AS text[])
    #         OR topics && CAST(:topics AS text[]))
    #     ORDER BY is_zone_match DESC, section_number
    #     """
    # )


    # async def retrieve_sections(
    #     session: AsyncSession, facts: ParcelFacts, cfg: AIConfig
    # ) -> list[OrdinanceSection]:
    #     zone = normalize_zone(facts.zone_code)
    #     zones = [zone] if zone else []
    #     topics = sorted({OVERLAY_TOPICS[o.layer] for o in facts.overlays})

    #     if not zones and not topics:
    #         return []

    #     rows = (
    #         (
    #             await session.execute(
    #                 _SQL,
    #                 {
    #                     "version": cfg.ordinance_version,
    #                     "zones": zones,
    #                     "topics": topics,
    #                 },
    #             )
    #         )
    #         .mappings()
    #         .all()
    #     )

    #     # Zone sections come first (ORDER BY), so truncation drops overlay text last.
    #     sections: list[OrdinanceSection] = []
    #     used = 0
    #     for r in rows:
    #         size = len(r["text"])
    #         if used + size > cfg.ordinance_char_budget:
    #             logger.warning(
    #                 "Ordinance budget reached for parcel %s; dropped section %s",
    #                 facts.parcel_id,
    #                 r["section_number"],
    #             )
    #             continue
    #         used += size
    #         sections.append(
    #             OrdinanceSection(
    #                 section_number=r["section_number"],
    #                 title=r["title"],
    #                 text=r["text"],
    #                 url=r["url"],
    #             )
    #         )
    #     return sections
