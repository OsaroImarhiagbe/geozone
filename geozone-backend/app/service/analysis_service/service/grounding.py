"""Turn raw model output into something we are willing to show: validate, then ground."""
import json
import re

from pydantic import ValidationError

from app.service.analysis_service.schemas.analysis_schema import (
    AnalysisContent,
    Citation,
    OrdinanceSectionRead,
    Uses,
)

NUMBER_RE = re.compile(r"\d+(?:\.\d+)?")
CONFIDENCE_STEP_DOWN = {"high": "medium", "medium": "low", "low": "low"}
DROP_RATIO_FOR_DOWNGRADE = 0.3


class AnalysisValidationError(Exception):
    """Model output was unparseable or did not match the schema."""


def _numbers(text: str) -> set[str]:
    return set(NUMBER_RE.findall(text.replace(",", "")))


def ground_analysis(raw: dict | str, sections: dict[str, OrdinanceSectionRead]) -> AnalysisContent:
    # 1. validate shape
    try:
        content = AnalysisContent.model_validate(raw if isinstance(raw, dict) else json.loads(raw))
    except (json.JSONDecodeError, ValidationError) as e:
        raise AnalysisValidationError(str(e)) from e

    dropped: list[str] = []

    # 2. keep only citations that point at a section we actually retrieved,
    #    and take the title from our data instead of trusting the model
    citations: dict[str, Citation] = {}
    for c in content.citations:
        section = sections.get(c.section)
        if section is None:
            dropped.append(f"citation to {c.section}")
            continue
        citations[c.id] = c.model_copy(update={"title": section.title})

    def figures_supported(value: str, ids: list[str]) -> bool:
        if "<" in value:  # placeholder like "<from ordinance>"
            return False
        cited = " ".join(sections[citations[i].section].text for i in ids)
        return _numbers(value) <= _numbers(cited)

    def keep_cited(items, label, figure_check=False):
        """Drop items with no surviving citation (and, for standards, unsupported figures)."""
        kept = []
        for item in items:
            ids = [i for i in item.citation_ids if i in citations]
            if not ids:
                dropped.append(label(item))
                continue
            if figure_check and not figures_supported(item.value, ids):
                dropped.append(f"{label(item)} (figure not found in cited text)")
                continue
            kept.append(item.model_copy(update={"citation_ids": ids}))
        return kept

    # 3. ground each claim type
    standards = keep_cited(content.development_standards, lambda s: s.label, figure_check=True)
    constraints = keep_cited(content.constraints, lambda c: c.title)
    uses = Uses(
        permitted=keep_cited(content.uses.permitted, lambda u: u.use),
        conditional=keep_cited(content.uses.conditional, lambda u: u.use),
        prohibited=keep_cited(content.uses.prohibited, lambda u: u.use),
    )

    # 4. only ship citations something still references
    used = {
        i
        for group in (standards, constraints, uses.permitted, uses.conditional, uses.prohibited)
        for item in group
        for i in item.citation_ids
    }

    # 5. say what was removed, and lower confidence if a lot was
    total = (
        len(content.development_standards)
        + len(content.constraints)
        + len(content.uses.permitted)
        + len(content.uses.conditional)
        + len(content.uses.prohibited)
    )
    confidence = content.confidence
    if total and len(dropped) / total >= DROP_RATIO_FOR_DOWNGRADE:
        confidence = CONFIDENCE_STEP_DOWN[confidence]

    return content.model_copy(
        update={
            "development_standards": standards,
            "constraints": constraints,
            "uses": uses,
            "citations": [c for cid, c in citations.items() if cid in used],
            "open_questions": content.open_questions
            + [f"Could not verify against the ordinance text: {d}" for d in dropped],
            "confidence": confidence,
        }
    )