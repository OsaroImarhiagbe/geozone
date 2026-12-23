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

import { useAuthStore } from "@/features/auth/store/useAuthStore";
// import { toast } from "sonner";
// import { useMockAnalysis } from "@/features/analysis/hooks/useMockAnalysis";

import { AnalysisResponse } from "@/features/analysis/types/type";

export default function MapExplorerPage() {
  const parcels = useSelectedParcels((state) => state.parcels);
  const selectedParcel = useMemo(() => {
    const first = parcels[0];

    if (!first) return null;

    return {
      parcel_id: first.parcel_id,
      pid: first.pid,
      address: first.address,
      zone_code: first.zone_code,
      land_desc: first.land_desc,
      land_sf: first.land_sf,
    };
  }, [parcels]);

  const [isSummaryOpen, setIsSummaryOpen] = useState(false);
  const [isAnalysisOpen, setIsAnalysisOpen] = useState(false);

  // setting analysis data from backend
  const [analysis, setAnalysis] = useState<AnalysisResponse | null>(null);

  const controllerRef = useRef<AbortController | null>(null);

  const { mutateAsync, data, isPending, error, reset } =
    useParcelAnalysis(setAnalysis);

  // const { analysis, isPending, error } = useMockAnalysis();

  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);

  // const AnalysisData = data ?? analysis;

  // Automatically show the summary when a parcel is selected.
  useEffect(() => {
    if (selectedParcel) {
      // eslint-disable-next-line react-hooks/set-state-in-effect
      setIsSummaryOpen(true);
    } else {
      setIsSummaryOpen((prev) => !prev);
      setIsAnalysisOpen(false);
    }
  }, [selectedParcel]);

  const openAnalysis = useCallback(() => {
    // if (!selectedParcel) return;
    setIsSummaryOpen(false);
    setIsAnalysisOpen(true);
  }, []);
  const openSummary = () => {
    setIsSummaryOpen(true);
    setIsAnalysisOpen(false);
  };

  // Cancel the active request.
  const abortAnalysis = useCallback(() => {
    controllerRef.current?.abort();
    controllerRef.current = null;

    // Reset TanStack's mutation state.
    reset();
  }, [reset]);

  // Cancel the request when the selected parcel changes.
  const previousParcelRef = useRef<string | null>(null);

  useEffect(() => {
    const currentParcelId = selectedParcel?.pid ?? null;

    if (previousParcelRef.current !== currentParcelId) {
      abortAnalysis();
      previousParcelRef.current = currentParcelId;
    }
  }, [selectedParcel?.pid, abortAnalysis]);

  // Cancel when the page unmounts.
  useEffect(() => {
    return () => {
      controllerRef.current?.abort();
    };
  }, []);
  // const handleGenerateAnalysis = () => {
  //   console.log("button has been clicked");
  // };
  const handleGenerateAnalysis = useCallback(async () => {
    // if (!isAuthenticated) {
    //   toast.error(
    //     "Login or create an account to generate analysis of the given parcel",
    //     {
    //       position: "top-right",
    //     },
    //   );
    //   return;
    // }

    // if (!selectedParcel?.parcel_id) return;

    // Cancel any previous request.
    controllerRef.current?.abort();
    const controller = new AbortController();
    controllerRef.current = controller;
    // Reset previous mutation status.
    reset();
    try {
      await mutateAsync({
        parcel_id: selectedParcel?.parcel_id ?? "",
        signal: controller.signal,
      });
      setIsAnalysisOpen(true);
      setIsSummaryOpen(false);
    } catch (error) {
      if (error instanceof Error && error.name === "AbortError") {
        return;
      }

      // Handle non-abort errors through mutation.error.
    } finally {
      if (controllerRef.current === controller) {
        controllerRef.current = null;
      }
    }
  }, [selectedParcel, mutateAsync, reset]);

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
            <p className="text-sm font-semibold tracking-tight">Munora</p>
            <p className="truncate text-xs text-muted-foreground">
              Map Explorer · Alexandria, VA
            </p>
          </div>
        </div>

        {/* Panel controls */}
        <div className="pointer-events-auto flex shrink-0 flex-wrap items-center justify-end gap-1.5 rounded-xl border bg-background/95 p-2 shadow-lg backdrop-blur-md sm:gap-2">
          <Button
            size="sm"
            variant="default"
            onClick={openSummary}
            className="hover:cursor-pointer"
            disabled={!selectedParcel}
          >
            <PanelTop className="h-4 w-4 sm:mr-2" />
            <span className="hidden sm:inline">AOI Summary</span>
          </Button>

          <Button
            size="sm"
            className="hover:cursor-pointer"
            variant="default"
            onClick={openAnalysis}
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
      {isSummaryOpen && selectedParcel && !isAnalysisOpen && (
        <section
          aria-label="Area of Interest summary"
          className="fixed right-3 top-24 z-20 sm:right-5 sm:top-28
            flex w-[min(400px,calc(100vw-1.5rem))]
            flex-col overflow-hidden rounded-xl border
            bg-[#111B2B] shadow-2xl backdrop-blur-md
            transition-[height] duration-200
            sm:right-5 h-[min(68dvh,680px)]"
        >
          <div className="flex shrink-0 items-center justify-between px-4 py-3">
            <div className="flex items-center gap-2">
              <PanelTop className="h-4 w-4 text-white" />
              <h2 className="text-sm font-semibold text-white">
                Parcel Summary
              </h2>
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
      {isAnalysisOpen ||
        (isPending && (
          <section
            aria-label="AI parcel analysis"
            className="fixed bottom-3 left-3 right-3 z-20
            sm:bottom-5 sm:left-auto sm:right-5
            flex w-[min(540px,calc(100vw-1.5rem))]
            flex-col overflow-hidden rounded-xl border
            bg-[#111B2B] shadow-2xl backdrop-blur-md
            transition-[height] duration-200
            sm:bottom-5 sm:right-5 h-[min(70dvh,680px)]"
          >
            <div className="flex shrink-0 items-center justify-between border-b px-4 py-3">
              <div className="flex items-center gap-2">
                <Bot className="h-4 w-4 text-primary" />
                <h2 className="text-sm font-semibold text-white font-mono">
                  Parcel Analysis
                </h2>
              </div>

              <Button
                size="icon"
                variant="default"
                className="h-8 w-8 hover:cursor-pointer"
                aria-label="Close AI analysis"
                onClick={() => setIsAnalysisOpen(false)}
              >
                <X className="h-4 w-4" />
              </Button>
            </div>

            <div className="min-h-0 flex-1 overflow-hidden">
              <AnalysisChat
                analysis={analysis}
                isPending={isPending}
                error={error}
              />
            </div>
          </section>
        ))}
    </main>
  );
}
