"use client";

import { useMemo, useRef, useCallback, useEffect, useState } from "react";
import { ArrowLeft, Bot, MapPinned, PanelTop, Sparkles, X } from "lucide-react";

import Link from "next/link";
import Map from "@/features/dashboard/components/map";
import AOISummary from "@/features/dashboard/components/aoi-summary";
import AnalysisChat from "@/features/analysis/components/analysis-chat";
import MapToolbar, {
  type ToolbarAction,
} from "@/features/dashboard/components/map-toolbar";

import { useSelectedParcels } from "@/features/dashboard/store/useDashboardStore";

import { useParcelAnalysis } from "@/features/analysis/hooks/useAnalysis";
import { Button } from "@/components/ui/button";

// import { useAuthStore } from "@/features/auth/store/useAuthStore";
// import { toast } from "sonner";
// import { useMockAnalysis } from "@/features/analysis/hooks/useMockAnalysis";

import { AnalysisResponse } from "@/features/analysis/types/type";

type Panel = "summary" | "analysis" | null;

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

  // Only one panel can be open, so they can never overlap.
  const [activePanel, setActivePanel] = useState<Panel>(null);
  const [searchQuery, setSearchQuery] = useState("");

  // setting analysis data from backend
  const [analysis, setAnalysis] = useState<AnalysisResponse | null>(null);

  const controllerRef = useRef<AbortController | null>(null);

  const { mutateAsync, isPending, error, reset } =
    useParcelAnalysis(setAnalysis);

  // const { analysis, isPending, error } = useMockAnalysis();
  // const isAuthenticated = useAuthStore((state) => state.isAuthenticated);

  const togglePanel = useCallback((panel: Exclude<Panel, null>) => {
    setActivePanel((current) => (current === panel ? null : panel));
  }, []);

  // Cancel the active request.
  const abortAnalysis = useCallback(() => {
    controllerRef.current?.abort();
    controllerRef.current = null;

    // Reset TanStack's mutation state.
    reset();
  }, [reset]);

  // On parcel change: drop the old request and result, then show the summary.
  const previousParcelRef = useRef<string | null>(null);

  useEffect(() => {
    const currentParcelId = selectedParcel?.pid ?? null;
    if (previousParcelRef.current === currentParcelId) return;
    previousParcelRef.current = currentParcelId;

    abortAnalysis();
    // eslint-disable-next-line react-hooks/set-state-in-effect
    setAnalysis(null);
    setActivePanel(currentParcelId ? "summary" : null);
  }, [selectedParcel?.pid, abortAnalysis]);

  // Cancel when the page unmounts.
  useEffect(() => {
    return () => {
      controllerRef.current?.abort();
    };
  }, []);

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

    if (!selectedParcel?.parcel_id) return;

    // Cancel any previous request.
    controllerRef.current?.abort();
    const controller = new AbortController();
    controllerRef.current = controller;

    reset();
    setAnalysis(null);
    // Open now so loading and errors are visible. If the user closes the
    // panel mid-request, it stays closed.
    setActivePanel("analysis");

    try {
      await mutateAsync({
        parcel_id: selectedParcel.parcel_id,
        signal: controller.signal,
      });
    } catch {
      // Errors are rendered through mutation.error.
    } finally {
      if (controllerRef.current === controller) {
        controllerRef.current = null;
      }
    }
  }, [selectedParcel, mutateAsync, reset]);

  const handleSearch = (query: string) => {
    // TODO: look up the parcel, select it in the store and move the map to it.
    console.log("search:", query);
  };

  // Add new toolbar buttons here.
  const toolbarActions: ToolbarAction[] = [
    {
      id: "summary",
      label: "AOI summary",
      icon: PanelTop,
      active: activePanel === "summary",
      disabled: !selectedParcel,
      onClick: () => togglePanel("summary"),
    },
    {
      id: "analysis",
      label: "AI analysis",
      icon: Sparkles,
      active: activePanel === "analysis",
      disabled: !selectedParcel,
      onClick: () => togglePanel("analysis"),
    },
  ];

  return (
    <main className="relative h-dvh w-full overflow-hidden bg-background">
      {/* Full-screen map */}
      <div className="absolute inset-0 z-0">
        <Map mode="full" />
      </div>

      {/* Floating header: toolbar is centered; stacks under the nav below md */}
      <header className="pointer-events-none absolute inset-x-0 top-0 z-30 flex flex-col items-start gap-2 p-3 sm:p-5">
        <div className="pointer-events-auto flex min-w-0 items-center gap-2 rounded-xl border bg-background/95 p-2 shadow-lg backdrop-blur-md">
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

          {/* Hidden on mid widths to make room for search */}
          <div className="min-w-0 md:hidden lg:block">
            <p className="text-sm font-semibold tracking-tight">Munora</p>
            <p className="truncate text-xs text-muted-foreground">
              Map Explorer · Alexandria, VA
            </p>
          </div>
        </div>

        <div className="flex w-full justify-center md:absolute md:left-1/2 md:top-5 md:w-auto md:-translate-x-1/2">
          <MapToolbar
            query={searchQuery}
            onQueryChange={setSearchQuery}
            onSearch={handleSearch}
            actions={toolbarActions}
          />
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
      {activePanel === "summary" && selectedParcel && (
        <section
          aria-label="Area of Interest summary"
          className="fixed right-3 top-36 z-20 flex h-[min(68dvh,680px)] max-h-[calc(100dvh-10rem)] w-[min(400px,calc(100vw-1.5rem))] flex-col overflow-hidden rounded-xl border bg-[#111B2B] shadow-2xl backdrop-blur-md sm:right-5 md:top-28 md:max-h-[calc(100dvh-8rem)]"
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
              className="h-8 w-8 cursor-pointer text-white hover:bg-white/10 hover:text-white"
              aria-label="Close AOI summary"
              onClick={() => setActivePanel(null)}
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
      {activePanel === "analysis" && (
        <section
          aria-label="AI parcel analysis"
          className="fixed bottom-3 left-3 z-20 flex h-[min(70dvh,680px)] max-h-[calc(100dvh-10rem)] w-[min(540px,calc(100vw-1.5rem))] flex-col overflow-hidden rounded-xl border bg-[#111B2B] shadow-2xl backdrop-blur-md sm:bottom-5 sm:left-auto sm:right-5 md:max-h-[calc(100dvh-8rem)]"
        >
          <div className="flex shrink-0 items-center justify-between border-b px-4 py-3">
            <div className="flex items-center gap-2">
              <Bot className="h-4 w-4 text-primary" />
              <h2 className="font-mono text-sm font-semibold text-white">
                Parcel Analysis
              </h2>
            </div>

            <Button
              size="icon"
              variant="default"
              className="h-8 w-8 cursor-pointer"
              aria-label="Close AI analysis"
              onClick={() => setActivePanel(null)}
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
      )}
    </main>
  );
}
