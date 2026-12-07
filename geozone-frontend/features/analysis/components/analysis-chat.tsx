"use client";

import { ScrollArea } from "@/components/ui/scroll-area";
import { Skeleton } from "@/components/ui/skeleton";

import AnalysisCard from "@/features/analysis/components/analysis-card";

import { useParcelAnalysis } from "@/features/analysis/hooks/useAnalysis";

export default function AnalysisChat() {
  const { data: analysis, isPending, isError, error } = useParcelAnalysis();
  return (
    <div className="flex h-full min-h-0 flex-col">
      <ScrollArea className="min-h-0 flex-1">
        <div role="log" aria-live="polite" className="space-y-5 p-4">
          {/* Assistant message */}
          <div className="flex items-start gap-3">
            <div className="min-w-0 flex-1 space-y-3">
              <div className="text-sm font-semibold">GeoZone AI</div>

              {error ? (
                <p role="alert" className="text-sm text-destructive">
                  {error.message}
                </p>
              ) : isPending && !analysis ? (
                <div className="space-y-3 rounded-lg border p-4">
                  <Skeleton className="h-4 w-3/4" />
                  <Skeleton className="h-4 w-full" />
                  <Skeleton className="h-4 w-5/6" />
                  <Skeleton className="h-24 w-full" />
                </div>
              ) : analysis ? (
                <AnalysisCard data={analysis} />
              ) : (
                <p className="text-sm text-muted-foreground">
                  Select a parcel and generate an analysis to get started.
                </p>
              )}
            </div>
          </div>
        </div>
      </ScrollArea>
    </div>
  );
}
