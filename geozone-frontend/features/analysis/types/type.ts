/* ----------------------------- types ----------------------------- */

export type GenerateAnalysisParams = {
  parcel_id: string;
  signal: AbortSignal;
  onPartial: (data: AnalysisResponse) => void;
};
// Analysis types. Match the backend AnalysisEnvelope (status, facts, flags, analysis, meta, disclaimer).
export type Citation = { id: string; section: string; title?: string | null };

type UseItem = { use: string; note?: string | null; citation_ids: string[] };
type Standard = {
  label: string;
  value: string;
  explanation: string;
  citation_ids: string[];
};
type Constraint = { title: string; detail: string; citation_ids: string[] };
type NextStep = { action: string; reason: string };

export type Overlay = {
  layer: "height" | "historic" | "parking";
  name: string;
  overlap_pct: number;
};

export type Rezoning = {
  adopted_date: string;
  from_zone: string | null;
  to_zone: string | null;
  has_proffer: boolean;
};

export type ParcelFacts = {
  parcel_id: string;
  address: string | null;
  zone_code: string;
  zone_description: string | null;
  lot_area_sqft: number;
  overlays: Overlay[];
  rezoning: Rezoning | null;
};

export type Flag = {
  code: string;
  severity: "info" | "warning";
  message: string;
};

export type AnalysisContent = {
  summary: string;
  confidence: "high" | "medium" | "low";
  uses: {
    permitted: UseItem[];
    conditional: UseItem[];
    prohibited: UseItem[];
  };
  development_standards: Standard[];
  constraints: Constraint[];
  next_steps: NextStep[];
  open_questions: string[];
  citations: Citation[];
};

export type AnalysisResponse = {
  status: "ok" | "insufficient_data";
  facts: ParcelFacts;
  flags: Flag[];
  analysis: AnalysisContent | null; // null when status is "insufficient_data"
  meta: {
    cached: boolean;
    generated_at: string;
    model: string;
    prompt_version: string;
    ordinance_version: string;
  };
  disclaimer: string;
};
export type BuildOption = {
  use: string;
  status: "permitted" | "conditional" | "prohibited";
  constraints: string[];
  citation_ids: string[];
};

export type Msg =
  | { id: string; role: "user"; type: "text"; text: string }
  | {
      id: string;
      role: "assistant";
      type: "text";
      text: string;
      streaming?: boolean;
    }
  | {
      id: string;
      role: "assistant";
      type: "analysis";
      data: AnalysisResponse | null;
    }
  | {
      id: string;
      role: "assistant";
      type: "build_options";
      options: BuildOption[];
      citations: Citation[];
    }
  | { id: string; role: "assistant"; type: "error"; text: string };
