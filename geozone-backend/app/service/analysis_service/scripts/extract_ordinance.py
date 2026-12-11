"""
Extract ordinance sections from the city's PDFs into a DRAFT ordinances.json.

Usage (run from your project root):
  pip install pdfplumber
  python -m app.service.analysis_service.scripts.extract_ordinances \
      "data/ordinances/raw/article-3.pdf::<url of that pdf>" \
      data/ordinances/raw/article-7.pdf \
      --out data/ordinances/ordinances.draft.json

  Add --check to only report problems and write nothing.

Each PDF argument is `path` or `path::source_url`.

Tagging: sections with an empty `applies_to` are never retrieved. Pass --zone-map to tag them:
  {"3-300": ["zone:R8"], "3-400": ["zone:R5"], "10-100": ["overlay:historic"]}
A key like "3-300" tags every section in that hundred-block (3-301 ... 3-399); a full section
number like "3-306" adds tags to that one section (use it for sections shared by several zones).
Use the zone codes exactly as they appear in your database ("R8", not "R-8"). The report lists
the zone headings found, so you can see which keys to write. Without --zone-map, applies_to is
left empty for you to fill in by hand. Then feed the file to ingest_ordinances.py.

Heading formats handled (the dash and the "Sec." prefix are both optional):
  Sec. 3-300 R-8 Residential /Single-family zone.     zone heading, no body: used as a title prefix
  3-302 Permitted uses.                               section
  3-302.1 Administrative special uses.                section
  3-303 Special uses. The following uses may ...      section with the body on the same line
"""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

import pdfplumber

NUMBER = r"\d{1,2}-\d{3,4}(?:\.\d+)?"
HEADING_RE = re.compile(rf"^(?:Sec(?:tion)?\.?\s+)?({NUMBER})\s*[-–—]?\s+([A-Z].*)$")
REFERENCE_RE = re.compile(rf"\b({NUMBER})\b")
PAGE_NO_RE = re.compile(r"^\s*(?:Page\s+)?\d+(?:\s+of\s+\d+)?\s*$", re.I)
TAG_RE = re.compile(r"^(?:general|zone:.+|overlay:(?:historic|height|parking))$")
MIN_SECTION_CHARS = 40
MIN_CHARS_PER_PAGE = 100  # below this the PDF is probably scanned and needs OCR
TOP_REFERENCES = 15


def read_pdf(path: Path) -> tuple[list[str], list[int]]:
    """Return the text of each page, and the page numbers that contain tables."""
    pages, table_pages = [], []
    with pdfplumber.open(path) as pdf:
        for number, page in enumerate(pdf.pages, start=1):
            pages.append(page.extract_text() or "")
            if page.find_tables():
                table_pages.append(number)
    return pages, table_pages


def clean_pages(pages: list[str]) -> list[str]:
    """Flatten pages into lines, dropping page numbers and running headers/footers."""
    page_lines = [[l.strip() for l in p.splitlines() if l.strip()] for p in pages]

    def edges(lines: list[str]) -> list[str]:
        return lines[:2] + lines[-2:]

    counts = Counter(l for lines in page_lines for l in set(edges(lines)))
    repeated = {l for l, n in counts.items() if len(pages) >= 3 and n >= len(pages) / 2}

    out: list[str] = []
    for lines in page_lines:
        for i, line in enumerate(lines):
            at_edge = i < 2 or i >= len(lines) - 2
            is_header = line in repeated and at_edge and not HEADING_RE.match(line)
            if PAGE_NO_RE.match(line) or is_header:
                continue
            out.append(line)
    return out


def split_sections(lines: list[str]) -> list[dict]:
    sections: list[dict] = []
    current = None
    for line in lines:
        if m := HEADING_RE.match(line):
            title, _, rest = m[2].partition(". ")  # "Special uses. The following..." run-in body
            if title.strip(" .").lower() == "reserved" and rest:  # "Reserved. Rooming houses." -> real title
                title, _, rest = rest.partition(". ")
            current = {"number": m[1], "title": title.strip(" ."), "lines": [rest] if rest else []}
            sections.append(current)
        elif current is not None:
            current["lines"].append(line)
    return sections


def dedupe(sections: list[dict]) -> tuple[list[dict], list[str]]:
    """Drop body-less repeats (table-of-contents entries). Two real copies of a section are fatal."""
    by_number: dict[str, list[dict]] = {}
    for s in sections:
        by_number.setdefault(s["number"], []).append(s)

    kept, fatal = [], []
    for number, copies in by_number.items():
        with_body = [c for c in copies if c["lines"]]
        if len(with_body) > 1:
            fatal.append(f"duplicate section number {number} with text in both copies")
        kept.append((with_body or copies)[0])
    order = {id(s): i for i, s in enumerate(sections)}
    return sorted(kept, key=lambda s: order[id(s)]), fatal


def block_of(number: str) -> tuple[str, int]:
    """3-302.1 -> ("3", 3): the hundred-block a section belongs to."""
    article, rest = number.split("-")
    return article, int(re.match(r"\d+", rest)[0]) // 100


def block_key(number: str) -> str:
    """3-302.1 -> "3-300", 3-1402 -> "3-1400": the zone-map key for a section's block."""
    article, hundreds = block_of(number)
    return f"{article}-{hundreds * 100}"


def apply_zone_headings(sections: list[dict]) -> tuple[list[dict], list[tuple[str, str]]]:
    """
    A body-less heading followed by a section in the same hundred-block (e.g. "3-300 R-8 ...")
    names that block. Drop it and prefix the block's section titles with it, so a citation
    reads "R-8 Residential /Single-family zone: Permitted uses".
    """
    out, group, headings = [], None, []
    for i, s in enumerate(sections):
        block = block_of(s["number"])
        nxt = sections[i + 1] if i + 1 < len(sections) else None
        if not s["lines"] and nxt and block_of(nxt["number"]) == block:
            group = (block, s["title"])
            headings.append((block_key(s["number"]), s["title"]))
            continue
        if group and group[0] == block:
            s = {**s, "title": f"{group[1]}: {s['title']}"}
        out.append(s)
    return out, headings


def sort_key(number: str) -> tuple[int, ...]:
    return tuple(int(part) for part in re.split(r"[-.]", number))


def find_warnings(sections: list[dict]) -> list[str]:
    warnings = []
    numbers = [s["number"] for s in sections]
    if numbers:
        dominant = Counter(n.split("-")[0] for n in numbers).most_common(1)[0][0]
        for s in sections:
            if s["number"].split("-")[0] != dominant:
                warnings.append(f"{s['number']} is outside article {dominant}: possible false heading match")
            if len("\n".join(s["lines"])) < MIN_SECTION_CHARS:
                warnings.append(f"{s['number']} has almost no text: check the split")
        for prev, cur in zip(numbers, numbers[1:]):
            if sort_key(cur) < sort_key(prev):
                warnings.append(f"{cur} appears after {prev}: out of order")
    return warnings


def process(spec: str) -> tuple[list[dict], list[tuple[str, str]], bool]:
    path_str, _, source_url = spec.partition("::")
    path = Path(path_str)
    pages, table_pages = read_pdf(path)

    if sum(len(p) for p in pages) / max(len(pages), 1) < MIN_CHARS_PER_PAGE:
        print(f"[{path.name}] almost no extractable text: probably a scanned PDF, needs OCR", file=sys.stderr)
        return [], [], True

    raw = split_sections(clean_pages(pages))
    sections, fatal = dedupe(raw)
    sections, headings = apply_zone_headings(sections)
    warnings = find_warnings(sections)
    excerpted = [s["number"] for s in sections if any("***" in line for line in s["lines"])]
    if excerpted:
        fatal.append(
            f"{len(excerpted)} sections contain '***' (text omitted in the source), e.g. {excerpted[:5]}. "
            "This PDF is an excerpt, not the full text. Do not ingest it; use the full codified text."
        )

    print(f"[{path.name}] {len(sections)} sections, {len(warnings)} warnings, {len(fatal)} errors")
    for msg in fatal:
        print(f"  ERROR   {msg}")
    for msg in warnings:
        print(f"  WARN    {msg}")
    if table_pages:
        print(f"  REVIEW  tables on pages {table_pages}: check those sections by hand")

    entries = [
        {
            "number": s["number"],
            "title": s["title"],
            "article": s["number"].split("-")[0],
            "text": "\n".join(s["lines"]),
            "applies_to": [],
            "source_url": source_url or None,
        }
        for s in sections
    ]
    return entries, headings, bool(fatal)


def load_zone_map(path: Path) -> dict[str, list[str]]:
    zone_map = json.loads(path.read_text())
    bad = [f"{key}: {tag}" for key, tags in zone_map.items() for tag in tags if not TAG_RE.match(tag)]
    if bad:
        sys.exit(f"Invalid tags in {path.name} (use general, zone:<code> or overlay:historic|height|parking): {bad}")
    return zone_map


def apply_zone_map(entries: list[dict], zone_map: dict[str, list[str]]) -> None:
    """Tag each section from its hundred-block key and from its own number."""
    used_keys: set[str] = set()
    for e in entries:
        tags: list[str] = []
        for key in (block_key(e["number"]), e["number"]):
            if key in zone_map:
                used_keys.add(key)
                tags += [t for t in zone_map[key] if t not in tags]
        e["applies_to"] = tags

    unused = sorted(set(zone_map) - used_keys)
    untagged = [e["number"] for e in entries if not e["applies_to"]]
    print(f"\nTagged {len(entries) - len(untagged)} of {len(entries)} sections from the zone map.")
    if unused:
        print(f"  WARN    zone-map keys that matched no section (typo?): {unused}")
    if untagged:
        shown = ", ".join(untagged[:10]) + (" ..." if len(untagged) > 10 else "")
        print(f"  WARN    {len(untagged)} sections have no tags and will never be retrieved: {shown}")


def report_headings(headings: list[tuple[str, str]]) -> None:
    if headings:
        print("\nZone headings found (use these keys in the zone map):")
        for key, title in headings:
            print(f"  {key:<8} {title}")


def report_references(entries: list[dict]) -> None:
    """Sections that the extracted text points to but that are not in this extraction."""
    have = {e["number"] for e in entries}
    refs = Counter(
        ref
        for e in entries
        for ref in REFERENCE_RE.findall(e["text"])
        if ref not in have and ref != e["number"]
    )
    if refs:
        print("\nReferenced by the extracted text but not extracted (consider ingesting):")
        for ref, count in refs.most_common(TOP_REFERENCES):
            print(f"  {ref}  (mentioned {count}x)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("pdfs", nargs="+", help="path or path::source_url")
    parser.add_argument("--out", type=Path, help="where to write the draft JSON")
    parser.add_argument("--check", action="store_true", help="report problems only, write nothing")
    parser.add_argument("--zone-map", type=Path, help="JSON file mapping section blocks to applies_to tags")
    args = parser.parse_args()

    zone_map = load_zone_map(args.zone_map) if args.zone_map else None
    all_entries: list[dict] = []
    all_headings: list[tuple[str, str]] = []
    failed = False
    for spec in args.pdfs:
        entries, headings, has_fatal = process(spec)
        all_entries += entries
        all_headings += headings
        failed = failed or has_fatal

    for n, c in Counter(e["number"] for e in all_entries).items():
        if c > 1:
            print(f"ERROR   {n} appears more than once across the input PDFs")
            failed = True

    report_headings(all_headings)
    if zone_map is not None:
        apply_zone_map(all_entries, zone_map)
    report_references(all_entries)
    if failed:
        sys.exit(1)
    if args.check:
        return
    if not args.out:
        parser.error("--out is required unless --check is set")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(all_entries, indent=2, ensure_ascii=False))
    print(f"\nWrote {len(all_entries)} sections to {args.out}. Review applies_to before ingesting.")


if __name__ == "__main__":
    main()