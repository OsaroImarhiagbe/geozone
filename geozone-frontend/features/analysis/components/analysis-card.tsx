import { Badge } from "@/components/ui/badge";
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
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
        <sup key={id} className="ml-0.5 text-xs text-muted-foreground">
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
      <h4 className="text-sm font-semibold">{title}</h4>
      {children}
    </section>
  );
}

export default function AnalysisCard({ data }: AnalysisCardProps) {
  const { facts, analysis } = data;

  const overlays = [
    facts.historic_district,
    facts.height_district,
    facts.parking_district,
  ].filter(Boolean) as string[];

  const useGroups = [
    ["Permitted", analysis.permitted_uses],
    ["Needs a special permit", analysis.conditional_uses],
    ["Not allowed", analysis.prohibited_uses],
  ] as const;

  return (
    <Card className="w-full">
      <CardHeader>
        <CardTitle className="text-lg">
          {facts.address ?? "Selected parcel"}
        </CardTitle>

        <CardDescription>
          Zone {facts.zone_code}
          {facts.zone_description ? `, ${facts.zone_description}` : ""}
        </CardDescription>

        <dl className="mt-2 grid grid-cols-[auto_1fr] gap-x-4 gap-y-1 text-sm">
          <dt className="text-muted-foreground">Lot size</dt>
          <dd>{Math.round(facts.lot_area_sqft).toLocaleString()} sq ft</dd>

          {facts.last_amendment && (
            <>
              <dt className="text-muted-foreground">Last rezoning</dt>
              <dd>
                {facts.last_amendment.from_zone} to{" "}
                {facts.last_amendment.to_zone},{" "}
                {facts.last_amendment.adopted_date}
                {facts.last_amendment.has_proffer ? " (with proffer)" : ""}
              </dd>
            </>
          )}
        </dl>

        {overlays.length > 0 && (
          <div className="mt-2 flex flex-wrap gap-1.5">
            {overlays.map((overlay) => (
              <Badge key={overlay} variant="outline">
                {overlay}
              </Badge>
            ))}
          </div>
        )}
      </CardHeader>

      <CardContent className="space-y-5">
        {/* Summary */}
        <div className="space-y-2">
          <p className="text-sm leading-relaxed">{analysis.summary}</p>

          <Badge
            variant={
              analysis.confidence === "high"
                ? "default"
                : analysis.confidence === "medium"
                  ? "secondary"
                  : "destructive"
            }
          >
            {confidenceLabel[analysis.confidence]}
          </Badge>
        </div>

        {/* Development standards */}
        {analysis.development_standards.length > 0 && (
          <Section title="Development standards">
            <dl className="divide-y rounded-md border text-sm">
              {analysis.development_standards.map((standard) => (
                <div
                  key={standard.label}
                  className="grid grid-cols-[8rem_1fr] gap-3 p-2.5"
                >
                  <dt className="font-medium">{standard.label}</dt>

                  <dd>
                    <span className="font-semibold">{standard.value}</span>

                    <span className="text-muted-foreground">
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
        {useGroups.some(([, items]) => items.length > 0) && (
          <Section title="Land uses">
            <div className="grid gap-4 text-sm sm:grid-cols-3">
              {useGroups
                .filter(([, items]) => items.length > 0)
                .map(([title, items]) => (
                  <div key={title} className="space-y-1">
                    <p className="font-medium">{title}</p>

                    <ul className="space-y-1 text-muted-foreground">
                      {items.map((item) => (
                        <li key={item.use}>
                          {item.use}
                          <Citations ids={item.citation_ids} />
                        </li>
                      ))}
                    </ul>
                  </div>
                ))}
            </div>
          </Section>
        )}

        {/* Overlay effects */}
        {analysis.overlay_effects.map((overlay) => (
          <Section key={overlay.overlay} title={overlay.name}>
            <p className="text-sm text-muted-foreground">
              {overlay.what_it_means}
              <Citations ids={overlay.citation_ids} />
            </p>
          </Section>
        ))}

        {/* Zoning history */}
        {analysis.zoning_history && (
          <Section title="Zoning history">
            <p className="text-sm text-muted-foreground">
              {analysis.zoning_history}
            </p>
          </Section>
        )}

        {/* Next steps */}
        {analysis.next_steps.length > 0 && (
          <Section title="Next steps">
            <ol className="list-decimal space-y-1 pl-5 text-sm">
              {analysis.next_steps.map((step) => (
                <li key={step}>{step}</li>
              ))}
            </ol>
          </Section>
        )}

        {/* Open questions */}
        {analysis.open_questions.length > 0 && (
          <Section title="Not covered by the available text">
            <ul className="list-disc space-y-1 pl-5 text-sm text-muted-foreground">
              {analysis.open_questions.map((question) => (
                <li key={question}>{question}</li>
              ))}
            </ul>
          </Section>
        )}

        {/* Citations */}
        {analysis.citations.length > 0 && (
          <>
            <Separator />

            <Section title="Sources">
              <ol className="space-y-1 text-xs text-muted-foreground">
                {analysis.citations.map((citation) => (
                  <li key={citation.id}>
                    [{citation.id.replace(/\D/g, "")}] {citation.section}
                  </li>
                ))}
              </ol>
            </Section>
          </>
        )}
      </CardContent>

      <CardFooter>
        <p className="text-xs text-muted-foreground">
          Informational only, not legal advice. Confirm with the City of
          Alexandria.
        </p>
      </CardFooter>
    </Card>
  );
}
