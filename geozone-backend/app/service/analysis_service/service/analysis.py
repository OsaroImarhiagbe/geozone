from app.service.analysis_service.infrastructure.analysis_dal.postgresql.analysis_dal import AnalysisRepository
from app.service.parcels_service.service.parcels import ParcelsService
from app.service.analysis_service.infrastructure.ai_infrastructure.anthropic.anthropic_adapter import AnthropicAdapter

from app.service.parcels_service.schemas.parcel_schema import ParcelMetadata


from app.service.analysis_service.schemas.analysis_schema import AnalysisRequest


from uuid import UUID

from app.exceptions.base import InvalidFormatError,NotFoundError


from app.service.analysis_service.schemas.analysis_schema import (
    AnalysisResponse,
    Flag,
    ParcelFacts,
)

from collections import Counter


# from app.ai.validator import ground_content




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
            return InvalidFormatError(f"{parcel.parcel_id} is not a valid format")
        # we can add a logger here

        # step 2: call parcel service to get the metrics of the parcel based on parcel id
        parcel_metric = await self.__parcel_service.get_parcel_metrics_and_facts(parcel_id=parcel.parcel_id)

        # step 3: Return Not Found Error if parcel metric is none
        if parcel_metric is None:
            raise NotFoundError('No metrics for this parcel')

        # step 4: Build the context for Claude LLM API
        analysis_context = await self.build_analysis_context(parcel_metric=parcel_metric)

    # async def build_analysis_context(self,parcel_metric:ParcelMetadata) -> tuple[ParcelFacts, list[Flag], str] | None:
    #     """Convenience entry point for the service: facts, flags, and prompt block."""
    #     """
    #         Builds the factual context the LLM is grounded on.

    #         Everything here is deterministic (PostGIS + SQL). The LLM never computes or
    #         guesses these values; it only explains them.

    #         ASSUMPTIONS to verify against your schema (marked TODO below):
    #         - parcels(id, geom, address)           -> address column name
    #         - zoning(zone_code, ordinance_number, geom)
    #         - zoning_land_use_codes(code, description)
    #         - zoning_map_amendments(ordinance_number, adopted_date, from_zone, to_zone, has_proffer)
    #         - overlay layer tables and their name columns (see LAYER_TABLES)
    #         - all geometries share one SRID
    #         """

    #     facts = await build_parcel_facts(parcel_id)
    #     if facts is None:
    #         return None
    #     flags = self.build_flags(facts)
    #     return facts, flags, self.render_prompt_context(facts, flags)
    def build_analysis_prompt(
        parcel: ParcelContext,
        *,
        nearby: list[ParcelContext] | None = None,
        question: str | None = None,
    ) -> AnalysisPrompt:
        """Convenience entry point for the service: facts, flags, and prompt block."""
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
        blocks = [_section("parcel", parcel.model_dump())]

        if nearby:
            blocks.append(
                "<nearby_parcels>\n"
                + "\n".join(_section("parcel", p.model_dump()) for p in nearby)
                + "\n</nearby_parcels>"
            )

        blocks.append(
            f"<task>{question or 'Provide a general analysis of this parcel.'}</task>"
        )

        return AnalysisPrompt(
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": "\n\n".join(blocks)}],
        )

    
    def build_flags(self,facts: ParcelFacts) -> list[Flag]:
        """
        Deterministic warnings. These are shown to the user even if the LLM call
        fails or the model forgets to mention them. NO_ORDINANCE_TEXT is added by
        the service when retrieval returns nothing, not here.
        """
        flags: list[Flag] = []

        if facts.rezoning and facts.rezoning.has_proffer:
            flags.append(
                Flag(
                    code="PROFFER",
                    severity="warning",
                    message=(
                        "This parcel was rezoned with proffers. Additional binding conditions "
                        "may apply that are not part of the base zone rules."
                    ),
                )
            )

        if facts.zone_code and facts.zone_code.upper().startswith("CDD"):
            flags.append(
                Flag(
                    code="CDD",
                    severity="warning",
                    message=(
                        "This parcel is in a Coordinated Development District. Site-specific "
                        "approvals may override or add to the standard zone rules."
                    ),
                )
            )

        if any(o.layer == "historic" for o in facts.overlays):
            flags.append(
                Flag(
                    code="HISTORIC_DISTRICT",
                    severity="warning",
                    message=(
                        "This parcel is in a historic district. Exterior changes may require "
                        "design review before permitting."
                    ),
                )
            )

        counts = Counter(o.layer for o in facts.overlays)
        multi = sorted(layer for layer, n in counts.items() if n > 1)
        if multi:
            flags.append(
                Flag(
                    code="MULTI_DISTRICT",
                    severity="info",
                    message=(
                        "This parcel spans more than one district in: "
                        + ", ".join(multi)
                        + ". Rules from each may apply."
                    ),
                )
            )

        return flags

    def render_prompt_context(self,facts: ParcelFacts, flags: list[Flag]) -> str:
        """
        Serialize facts + flags into the block that goes into the LLM prompt.
        The wrapper text tells the model these values are authoritative.
        """
        payload = {
            "parcel_facts": facts.model_dump(mode="json"),
            "system_flags": [f.model_dump(mode="json") for f in flags],
        }
        return (
            "The following parcel facts were computed from city GIS data. They are "
            "authoritative. Do not change, recompute, or contradict them; explain them "
            "using only the ordinance excerpts provided.\n\n"
            + json.dumps(payload, indent=2, default=str)
        )

    



    # app/ai/context_builder.py




# # Ignore sliver overlaps from boundary noise (percent of the parcel's area)
# MIN_OVERLAP_PCT = 1.0

# # EPSG:2283 = NAD83 / Virginia North (ftUS). ST_Area on it returns square feet.
# AREA_SRID = 2283

# layer key -> (table, name column). Hard-coded whitelist: these values are
# interpolated into SQL, so they must never come from user input.
# LAYER_TABLES: dict[str, tuple[str, str]] = {
#     "height": ("height_districts", "district"),  # TODO confirm column name
#     "historic": ("historic_districts", "name"),  # TODO confirm column name
#     "parking": ("parking_districts", "name"),  # TODO confirm column name
#     "paid_parking": ("paid_parking_zones", "name"),  # TODO confirm column name
# }




