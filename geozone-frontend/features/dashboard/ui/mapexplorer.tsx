"use client";

import { useMemo, useRef, useCallback, useEffect, useState } from "react";
import { ArrowLeft, Bot, MapPinned, PanelTop, Sparkles, X } from "lucide-react";

import Link from "next/link";
import Map from "@/features/dashboard/components/map";
import AOISummary from "@/features/dashboard/components/aoi-summary";
import AnalysisChat from "@/features/analysis/components/analysis-chat";

import { useSelectedParcels } from "@/features/dashboard/store/useDashboardStore";

import { useParcelAnalysis } from "@/features/analysis/hooks/useAnalysis";
import { Button } from "@/components/ui/button";

export default function MapExplorerPage() {
  const parcels = useSelectedParcels((state) => state.parcels);
  const selectedParcel = useMemo(() => {
    const first = parcels[0];

    if (!first) return null;

    return {
      pid: first.pid,
      address: first.address,
      zone_code: first.zone_code,
      land_desc: first.land_desc,
      land_sf: first.land_sf,
    };
  }, [parcels]);

  const [isSummaryOpen, setIsSummaryOpen] = useState(false);
  const [isAnalysisOpen, setIsAnalysisOpen] = useState(false);

  const { mutateAsync, isPending, isError, error } = useParcelAnalysis();

  // Automatically show the summary when a parcel is selected.
  useEffect(() => {
    if (selectedParcel) {
      // eslint-disable-next-line react-hooks/set-state-in-effect
      setIsSummaryOpen(true);
    } else {
      setIsSummaryOpen(false);
      setIsAnalysisOpen(false);
    }
  }, [selectedParcel?.pid, selectedParcel]);

  const openAnalysis = () => {
    if (!selectedParcel) return;
    setIsAnalysisOpen(true);
  };

  const controllerRef = useRef<AbortController | null>(null);

  const abort = useCallback(() => {
    controllerRef.current?.abort();
    controllerRef.current = null;
    // mutate.reset();
  }, []);

  useEffect(() => {
    return () => {
      controllerRef.current?.abort();
    };
  }, []);

  const handleGenerateAnalysis = useCallback(async () => {
    if (!selectedParcel?.pid || isPending) return;

    // Cancel any previous parcel analysis.
    controllerRef.current?.abort();

    const controller = new AbortController();
    controllerRef.current = controller;

    // mutation.reset();

    try {
      await mutateAsync({
        parcelId: selectedParcel.pid,
        signal: controller.signal,
      });
    } catch (error) {
      if (error instanceof Error && error.name === "AbortError") {
        return;
      }
    }
  }, [isPending, mutateAsync, selectedParcel]);

  const bothPanelsOpen = isSummaryOpen && isAnalysisOpen;

  return (
    <main className="relative h-dvh w-full overflow-hidden bg-background">
      {/* Full-screen map */}
      <div className="absolute inset-0 z-0">
        <Map mode="full" />
      </div>

      {/* Top toolbar */}
      <header className="pointer-events-none absolute inset-x-0 top-0 z-30 flex items-start justify-between gap-2 p-3 sm:p-5">
        {/* Left navigation */}
        <div className="pointer-events-auto flex min-w-0 items-center gap-2 rounded-xl border bg-background/95 p-2.5 shadow-lg backdrop-blur-md sm:gap-3 sm:p-3">
          <Link
            href="/"
            aria-label="Back to dashboard"
            className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg border transition-colors hover:bg-muted"
          >
            <ArrowLeft className="h-4 w-4" />
          </Link>

          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-primary text-primary-foreground">
            <MapPinned className="h-5 w-5" />
          </div>

          <div className="min-w-0">
            <p className="text-sm font-semibold tracking-tight">GeoZone</p>
            <p className="truncate text-xs text-muted-foreground">
              Map Explorer · Alexandria, VA
            </p>
          </div>
        </div>

        {/* Panel controls */}
        <div className="pointer-events-auto flex shrink-0 flex-wrap items-center justify-end gap-1.5 rounded-xl border bg-background/95 p-2 shadow-lg backdrop-blur-md sm:gap-2">
          <Button
            size="sm"
            variant={isSummaryOpen ? "secondary" : "outline"}
            onClick={() => setIsSummaryOpen((open) => !open)}
            disabled={!selectedParcel}
          >
            <PanelTop className="h-4 w-4 sm:mr-2" />
            <span className="hidden sm:inline">AOI Summary</span>
          </Button>

          <Button
            size="sm"
            variant={isAnalysisOpen ? "secondary" : "default"}
            onClick={openAnalysis}
            disabled={!selectedParcel}
          >
            <Sparkles className="h-4 w-4 sm:mr-2" />
            <span className="hidden sm:inline">AI Analysis</span>
          </Button>
        </div>
      </header>

      {/* Selection guidance */}
      {!selectedParcel && (
        <div className="absolute bottom-6 left-1/2 z-10 -translate-x-1/2">
          <div className="flex items-center gap-2 whitespace-nowrap rounded-full border bg-background/95 px-4 py-2.5 text-sm shadow-lg backdrop-blur-md">
            <MapPinned className="h-4 w-4 text-primary" />
            Select a parcel on the map to explore its details
          </div>
        </div>
      )}

      {/* AOI Summary panel */}
      {isSummaryOpen && selectedParcel && (
        <section
          aria-label="Area of Interest summary"
          className={`
            fixed right-3 top-24 z-20 sm:right-5 sm:top-28
            flex w-[min(400px,calc(100vw-1.5rem))]
            flex-col overflow-hidden rounded-xl border
            bg-background/95 shadow-2xl backdrop-blur-md
            transition-[height] duration-200
            sm:right-5
            ${bothPanelsOpen ? "h-[min(30dvh,320px)]" : "h-[min(68dvh,680px)]"}
          `}
        >
          <div className="flex shrink-0 items-center justify-between border-b px-4 py-3">
            <div className="flex items-center gap-2">
              <PanelTop className="h-4 w-4" />
              <h2 className="text-sm font-semibold">Area of Interest</h2>
            </div>

            <Button
              size="icon"
              variant="ghost"
              className="h-8 w-8"
              aria-label="Close AOI summary"
              onClick={() => setIsSummaryOpen(false)}
            >
              <X className="h-4 w-4" />
            </Button>
          </div>

          <div className="min-h-0 flex-1 overflow-y-auto p-3">
            <AOISummary
              selectedParcel={selectedParcel}
              handleGenerateAnalysis={handleGenerateAnalysis}
              isPending={isPending}
              parcels={parcels}
            />
          </div>
        </section>
      )}

      {/* AI Analysis panel */}
      {isAnalysisOpen && selectedParcel && (
        <section
          aria-label="AI parcel analysis"
          className={`
            fixed bottom-3 left-3 right-3 z-20
            sm:bottom-5 sm:left-auto sm:right-5
            flex w-[min(440px,calc(100vw-1.5rem))]
            flex-col overflow-hidden rounded-xl border
            bg-background/95 shadow-2xl backdrop-blur-md
            transition-[height] duration-200
            sm:bottom-5 sm:right-5
            ${bothPanelsOpen ? "h-[min(45dvh,480px)]" : "h-[min(70dvh,680px)]"}
          `}
        >
          <div className="flex shrink-0 items-center justify-between border-b px-4 py-3">
            <div className="flex items-center gap-2">
              <Bot className="h-4 w-4 text-primary" />
              <h2 className="text-sm font-semibold">AI Parcel Analysis</h2>
            </div>

            <Button
              size="icon"
              variant="ghost"
              className="h-8 w-8"
              aria-label="Close AI analysis"
              onClick={() => setIsAnalysisOpen(false)}
            >
              <X className="h-4 w-4" />
            </Button>
          </div>

          <div className="min-h-0 flex-1 overflow-hidden">
            <AnalysisChat />
          </div>
        </section>
      )}
    </main>
  );
}
