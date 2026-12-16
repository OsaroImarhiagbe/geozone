/* ----------------------------- types ----------------------------- */

export type GenerateAnalysisParams = {
  parcel_id: string;
  signal: AbortSignal;
  onPartial: (data: AnalysisResponse) => void;
};
export type Citation = { id: string; section: string; quote?: string | null };
type Standard = {
  label: string;
  value: string;
  explanation: string;
  citation_ids: string[];
};
type UseItem = { use: string; note?: string | null; citation_ids: string[] };
type OverlayEffect = {
  overlay: string;
  name: string;
  what_it_means: string;
  citation_ids: string[];
};

export type ParcelFacts = {
  parcel_id: string;
  address: string | null;
  zone_code: string;
  zone_description: string | null;
  lot_area_sqft: number;
  height_district: string | null;
  historic_district: string | null;
  parking_district: string | null;
  last_amendment: {
    adopted_date: string;
    from_zone: string;
    to_zone: string;
    has_proffer?: boolean;
  } | null;
};

export type AnalysisContent = {
  summary: string;
  permitted_uses: UseItem[];
  conditional_uses: UseItem[];
  prohibited_uses: UseItem[];
  development_standards: Standard[];
  overlay_effects: OverlayEffect[];
  zoning_history: string | null;
  next_steps: string[];
  open_questions: string[];
  confidence: "high" | "medium" | "low";
  citations: Citation[];
};

export type AnalysisResponse = {
  facts: ParcelFacts;
  analysis: AnalysisContent;
  prompt_version: string;
  generated_at: string;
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
