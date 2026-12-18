"use client";
import { Info, TriangleAlert } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import {
  Card,
  CardContent,
  CardFooter,
  CardHeader,
  CardTitle,
  CardDescription,
} from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";

import { AnalysisResponse } from "../types/type";

type AnalysisCardProps = {
  data: AnalysisResponse;
};

const confidenceLabel = {
  high: "Strongly supported by the ordinance text",
  medium: "Some standards missing from the text",
  low: "Little of the ordinance text applies",
} as const;

function Citations({ ids }: { ids: string[] }) {
  if (!ids.length) return null;

  return (
    <>
      {ids.map((id) => (
        <sup key={id} className="ml-0.5 text-xs font-medium text-sky-400">
          [{id.replace(/\D/g, "")}]
        </sup>
      ))}
    </>
  );
}

function Section({
  title,
  children,
}: {
  title: string;
  children: React.ReactNode;
}) {
  return (
    <section className="space-y-2">
      <h4 className="text-sm font-semibold tracking-wide text-slate-200">
        {title}
      </h4>
      {children}
    </section>
  );
}

export default function AnalysisCard({ data }: AnalysisCardProps) {
  const { facts, flags, analysis, meta } = data;

  const useGroups = analysis
    ? (
        [
          ["Permitted", analysis.uses.permitted],
          ["Needs a special permit", analysis.uses.conditional],
          ["Not allowed", analysis.uses.prohibited],
        ] as const
      ).filter(([, items]) => items.length > 0)
    : [];

  return (
    <Card className="w-full border-slate-800 bg-[#111B2B] text-slate-100 shadow-none">
      <CardHeader className="space-y-3">
        <CardTitle className="text-lg font-semibold tracking-tight text-slate-100">
          {facts.address ?? "Selected parcel"}
        </CardTitle>

        <CardDescription className="text-sm text-slate-400">
          Zone {facts.zone_code}
          {facts.zone_description ? `, ${facts.zone_description}` : ""}
        </CardDescription>

        <dl className="mt-2 grid grid-cols-[auto_1fr] gap-x-4 gap-y-2 text-sm">
          <dt className="text-slate-400">Lot size</dt>
          <dd className="font-medium text-slate-200">
            {Math.round(facts.lot_area_sqft).toLocaleString()} sq ft
          </dd>

          {facts.rezoning && (
            <>
              <dt className="text-slate-400">Last rezoning</dt>
              <dd className="text-slate-200">
                {facts.rezoning.from_zone} to {facts.rezoning.to_zone},{" "}
                {facts.rezoning.adopted_date}
                {facts.rezoning.has_proffer ? " (with proffer)" : ""}
              </dd>
            </>
          )}
        </dl>

        {facts.overlays.length > 0 && (
          <div className="mt-2 flex flex-wrap gap-1.5">
            {facts.overlays.map((overlay) => (
              <Badge
                key={overlay.layer + overlay.name}
                variant="outline"
                className="border-sky-900/70 bg-sky-950/40 text-sky-300 hover:bg-sky-950/60"
              >
                {overlay.name}
                {overlay.overlap_pct < 100
                  ? ` (${Math.round(overlay.overlap_pct)}% of lot)`
                  : ""}
              </Badge>
            ))}
          </div>
        )}
      </CardHeader>

      <CardContent className="space-y-5">
        {/* Parcel flags */}
        {flags.length > 0 && (
          <ul className="space-y-2 text-sm">
            {flags.map((flag) => (
              <li key={flag.code + flag.message} className="flex gap-2">
                {flag.severity === "warning" ? (
                  <TriangleAlert
                    className="mt-0.5 size-4 shrink-0 text-amber-400"
                    aria-label="Warning"
                  />
                ) : (
                  <Info
                    className="mt-0.5 size-4 shrink-0 text-sky-400"
                    aria-label="Note"
                  />
                )}

                <span
                  className={
                    flag.severity === "warning"
                      ? "font-medium text-amber-200"
                      : "text-slate-400"
                  }
                >
                  {flag.message}
                </span>
              </li>
            ))}
          </ul>
        )}

        {!analysis ? (
          <p className="text-sm leading-relaxed text-slate-400">
            We don&apos;t have the zoning rules for zone {facts.zone_code}{" "}
            loaded yet, so no analysis was generated. The facts and notes above
            come directly from city data.
          </p>
        ) : (
          <>
            {/* Summary */}
            <div className="space-y-3">
              <p className="text-sm leading-relaxed text-slate-300">
                {analysis.summary}
              </p>

              <Badge
                variant="outline"
                className={
                  analysis.confidence === "high"
                    ? "border-emerald-800 bg-emerald-950/40 text-emerald-300"
                    : analysis.confidence === "medium"
                      ? "border-amber-800 bg-amber-950/40 text-amber-300"
                      : "border-rose-800 bg-rose-950/40 text-rose-300"
                }
              >
                {confidenceLabel[analysis.confidence]}
              </Badge>
            </div>

            {/* Development standards */}
            {analysis.development_standards.length > 0 && (
              <Section title="Development standards">
                <dl className="divide-y divide-slate-800 overflow-hidden rounded-lg border border-slate-800 bg-slate-900/30 text-sm">
                  {analysis.development_standards.map((standard) => (
                    <div
                      key={standard.label}
                      className="grid grid-cols-[8rem_1fr] gap-3 p-3"
                    >
                      <dt className="font-medium text-slate-300">
                        {standard.label}
                      </dt>

                      <dd className="min-w-0">
                        <span className="font-semibold text-slate-100">
                          {standard.value}
                        </span>

                        <span className="text-slate-400">
                          {" "}
                          {standard.explanation}
                        </span>

                        <Citations ids={standard.citation_ids} />
                      </dd>
                    </div>
                  ))}
                </dl>
              </Section>
            )}

            {/* Land uses */}

            {/* Land uses */}
            {useGroups.length > 0 && (
              <Section title="Land uses">
                <div className="grid gap-3 sm:grid-cols-3">
                  {useGroups.map(([title, items]) => (
                    <div
                      key={title}
                      className="min-w-0 space-y-3 rounded-lg border border-slate-800 bg-slate-900/50 p-4"
                    >
                      <p className="text-sm font-semibold text-slate-100">
                        {title}
                      </p>

                      <ul className="space-y-2 text-sm leading-relaxed text-slate-300">
                        {items.map((item) => (
                          <li key={item.use}>
                            <span className="font-medium text-slate-200">
                              {item.use}
                            </span>

                            {item.note && (
                              <span className="text-slate-300">
                                {" "}
                                — {item.note}
                              </span>
                            )}

                            <Citations ids={item.citation_ids} />
                          </li>
                        ))}
                      </ul>
                    </div>
                  ))}
                </div>
              </Section>
            )}

            {/* Constraints */}
            {analysis.constraints.map((constraint) => (
              <Section key={constraint.title} title={constraint.title}>
                <p className="text-sm leading-relaxed text-slate-400">
                  {constraint.detail} 111
                  <Citations ids={constraint.citation_ids} />
                </p>
              </Section>
            ))}

            {/* Next steps */}
            {analysis.next_steps.length > 0 && (
              <Section title="Next steps">
                <ol className="list-decimal space-y-3 pl-5 text-sm leading-relaxed text-slate-300 marker:text-slate-500">
                  {analysis.next_steps.map((step) => (
                    <li key={step.action}>
                      {step.action}
                      <span className="text-slate-400"> {step.reason}</span>
                    </li>
                  ))}
                </ol>
              </Section>
            )}

            {/* Open questions */}
            {analysis.open_questions.length > 0 && (
              <Section title="Not covered by the available text">
                <ul className="list-disc space-y-2 pl-5 text-sm leading-relaxed text-slate-300 marker:text-slate-500">
                  {analysis.open_questions.map((question) => (
                    <li key={question}>{question}</li>
                  ))}
                </ul>
              </Section>
            )}

            {/* Sources */}
            {analysis.citations.length > 0 && (
              <>
                <Separator className="bg-slate-800" />

                <Section title="Sources">
                  <ol className="space-y-2 text-sm leading-relaxed text-slate-300">
                    {analysis.citations.map((citation) => (
                      <li key={citation.id}>
                        <span className="font-medium text-sky-400">
                          [{citation.id.replace(/\D/g, "")}]
                        </span>{" "}
                        Sec. {citation.section}
                        {citation.title ? `, ${citation.title}` : ""}
                      </li>
                    ))}
                  </ol>
                </Section>
              </>
            )}
          </>
        )}
      </CardContent>

      <CardFooter className="border-t border-slate-800 pt-4 bg-[#111B2B]">
        <p className="text-xs leading-relaxed text-slate-400">
          {data.disclaimer} Based on ordinance text version{" "}
          <span className="font-medium text-slate-300">
            {meta.ordinance_version}
          </span>
          .
        </p>
      </CardFooter>
    </Card>
  );
}
