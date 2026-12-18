import { useEffect, useState } from "react";

/**
 * Fake data hook for previewing the analysis chat. No backend.
 * Shows the loading skeleton, then reveals the analysis one section at a time.
 *
 *   const { analysis, isPending, error } = useMockAnalysis();
 *   <AnalysisChat analysis={analysis} isPending={isPending} error={error} />
 */
const LOADING_MS = 1500; // skeleton time before the first section
const INTERVAL_MS = 1200; // gap between sections

// Made-up parcel, section numbers and figures.
const FULL = {
  status: "ok",
  facts: {
    parcel_id: "demo-0001",
    address: "123 Example St (demo data)",
    zone_code: "R8",
    zone_description: "Single-family",
    lot_area_sqft: 5400,
    overlays: [
      {
        layer: "historic",
        name: "Old and Historic Alexandria",
        overlap_pct: 100,
      },
      { layer: "height", name: "Height District 1", overlap_pct: 62.4 },
    ],
    rezoning: {
      adopted_date: "2024-03-12",
      from_zone: "R12",
      to_zone: "R8",
      has_proffer: true,
    },
  },
  flags: [
    {
      code: "HISTORIC_DISTRICT",
      severity: "warning",
      message:
        "This parcel is in a historic district. Exterior changes may require design review before permitting.",
    },
    {
      code: "PROFFER_ON_RECORD",
      severity: "warning",
      message:
        "A proffer was attached to the last rezoning and may restrict what can be built.",
    },
    {
      code: "PARTIAL_OVERLAY",
      severity: "info",
      message:
        "Only 62% of this parcel is inside Height District 1, so confirm which rules apply.",
    },
  ],
  analysis: {
    summary:
      "This is a single-family residential parcel inside a historic district, so most exterior work needs design review before a building permit. The lot is smaller than the zone's usual minimum, and a proffer from the 2024 rezoning may limit what you can build.",
    confidence: "medium",
    uses: {
      permitted: [
        { use: "Single-unit dwelling", note: null, citation_ids: ["c1"] },
        {
          use: "Two-unit dwelling",
          note: "on lots that meet the minimum size",
          citation_ids: ["c1"],
        },
      ],
      conditional: [
        { use: "Bed and breakfast", note: null, citation_ids: ["c2"] },
      ],
      prohibited: [
        { use: "Commercial parking lot", note: null, citation_ids: ["c1"] },
      ],
    },
    development_standards: [
      {
        label: "Minimum lot size",
        value: "8,000 sq ft",
        explanation:
          "Your lot is 5,400 sq ft, so it may be an existing nonconforming lot.",
        citation_ids: ["c3"],
      },
      {
        label: "Maximum height",
        value: "35 ft",
        explanation: "Limits how tall an addition or new building can be.",
        citation_ids: ["c3"],
      },
      {
        label: "Front yard",
        value: "25 ft",
        explanation:
          "Minimum distance between the street and the front of the house.",
        citation_ids: ["c3"],
      },
    ],
    constraints: [
      {
        title: "Historic district design review",
        detail:
          "Exterior changes are reviewed by the Board of Architectural Review before a permit is issued.",
        citation_ids: ["c4"],
      },
      {
        title: "Height district",
        detail:
          "About 62% of the lot is in a height district, which can set a lower limit than the base zone.",
        citation_ids: ["c5"],
      },
    ],
    next_steps: [
      {
        action:
          "Ask Planning & Zoning whether this is a legal nonconforming lot.",
        reason: "It decides which lot standards apply to additions.",
      },
      {
        action: "Request the proffer document from the 2024 rezoning.",
        reason:
          "Its conditions stay with the land and may be stricter than the zone.",
      },
      {
        action:
          "Contact Board of Architectural Review staff before designing exterior work.",
        reason: "Review scope depends on the type of work.",
      },
    ],
    open_questions: [
      "Whether the lot is a legal nonconforming lot",
      "Setbacks for accessory structures were not in the provided text.",
    ],
    citations: [
      {
        id: "c1",
        section: "3-302",
        title: "R-8 Residential /Single-family zone: Permitted uses",
      },
      {
        id: "c2",
        section: "3-303",
        title: "R-8 Residential /Single-family zone: Special uses",
      },
      {
        id: "c3",
        section: "3-306",
        title: "R-8 Residential /Single-family zone: Lot requirements",
      },
      {
        id: "c4",
        section: "10-105",
        title: "Certificate of appropriateness required",
      },
      {
        id: "c5",
        section: "6-404",
        title: "Potomac River Vicinity Height District",
      },
    ],
  },
  meta: {
    cached: false,
    generated_at: "2026-12-16T15:04:05Z",
    model: "demo-model",
    prompt_version: "v1",
    ordinance_version: "2026-12",
  },
  disclaimer:
    "Informational only, not legal advice. Confirm with the City of Alexandria Planning & Zoning department before making decisions.",
};

// Sections of `analysis` revealed together, in order. Facts and flags show with the first one.
const GROUPS = [
  ["summary", "confidence"],
  ["uses"],
  ["development_standards"],
  ["constraints"],
  ["next_steps"],
  ["open_questions", "citations"],
] as const;

const EMPTY = {
  summary: "",
  confidence: "medium",
  uses: { permitted: [], conditional: [], prohibited: [] },
  development_standards: [],
  constraints: [],
  next_steps: [],
  open_questions: [],
  citations: [],
};

// STEPS[n] = the full object with only the first n+1 groups filled in.
const STEPS = GROUPS.map((_, i) => {
  const analysis: Record<string, unknown> = { ...EMPTY };
  for (const key of GROUPS.slice(0, i + 1).flat()) {
    analysis[key] = (FULL.analysis as Record<string, unknown>)[key];
  }
  return { ...FULL, analysis };
});

export function useMockAnalysis() {
  const [analysis, setAnalysis] = useState<(typeof STEPS)[number] | null>(null);
  const [isPending, setIsPending] = useState(true);

  useEffect(() => {
    const timers = STEPS.map((step, i) =>
      setTimeout(
        () => {
          setAnalysis(step);
          setIsPending(false);
        },
        LOADING_MS + i * INTERVAL_MS,
      ),
    );
    return () => timers.forEach(clearTimeout);
  }, []);

  return { analysis, isPending, error: null };
}
