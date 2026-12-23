"use client";
import {
  MapPin,
  Sparkles,
  Ruler,
  Building2,
  Hash,
  MapPinned,
} from "lucide-react";
import { Spinner } from "@/components/ui/spinner";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";

interface Summary {
  selectedParcel: any;
  isPending: boolean;
  parcels: any;
  handleGenerateAnalysis: () => void;
}

export default function AOISummary({
  selectedParcel,
  isPending,
  parcels,
  handleGenerateAnalysis,
}: Summary) {
  if (!selectedParcel) {
    return (
      <Card className="flex h-full min-h-[350px] items-center justify-center rounded-xl border-white/10 bg-[#111B2B] text-slate-100">
        <CardContent className="flex flex-col items-center px-6 text-center">
          <div className="mb-4 flex h-14 w-14 items-center justify-center rounded-full bg-cyan-400/10">
            <MapPin className="h-6 w-6 text-cyan-400" />
          </div>

          <h3 className="font-semibold text-white">Select a property</h3>

          <p className="mt-2 max-w-[240px] text-sm leading-relaxed text-slate-400">
            Select a parcel on the map to view its zoning classification and
            property information.
          </p>
        </CardContent>
      </Card>
    );
  }

  const details = [
    {
      label: "PID",
      value: selectedParcel.pid,
      icon: Hash,
    },
    {
      label: "Property Address",
      value: selectedParcel.address,
      icon: MapPinned,
    },
    {
      label: "Land Area",
      value: selectedParcel.land_sf
        ? `${Number(selectedParcel.land_sf).toLocaleString()} sq ft`
        : "—",
      icon: Ruler,
    },
    {
      label: "Land Use",
      value: selectedParcel.land_desc ?? "—",
      icon: Building2,
    },
  ];

  return (
    <Card className="h-full gap-0 overflow-hidden rounded-xl border-white/10 bg-[#111B2B] py-0 text-slate-100 shadow-none">
      <CardHeader className="border-b border-white/10 px-4 py-4">
        <div className="flex items-center justify-between">
          <CardTitle className="text-sm font-semibold text-white font-mono">
            Property Overview
          </CardTitle>
          <Button
            variant="secondary"
            className="w-1/2 bg-white text-black font-mono text-sm hover:cursor-pointer"
            onClick={handleGenerateAnalysis}
            disabled={!parcels || isPending}
          >
            {isPending && <Spinner />}
            {isPending ? "Analyzing...." : "Analyze Parcel"}
          </Button>
        </div>

        <div className="mt-3 flex items-start gap-3">
          <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-cyan-400/10">
            <MapPin className="h-5 w-5 text-cyan-400" />
          </div>

          <div className="min-w-0">
            <p className="text-sm font-semibold text-white">
              {selectedParcel.address || "Selected Property"}
            </p>
            <p className="mt-1 text-xs text-slate-400">
              PID: {selectedParcel.pid}
            </p>
          </div>
        </div>
      </CardHeader>

      <CardContent className="min-h-0 flex-1 space-y-5 overflow-y-auto p-4 [scrollbar-width:none] [&::-webkit-scrollbar]:hidden">
        {/* Zoning classification */}
        <div className="rounded-xl border border-emerald-400/20 bg-emerald-400/[0.05] p-4">
          <div className="flex items-center gap-2">
            <Sparkles className="h-4 w-4 text-emerald-400" />
            <span className="text-xs font-medium text-emerald-400">
              Zoning Classification
            </span>
          </div>

          <div className="mt-3">
            <h2 className="text-3xl font-bold tracking-tight text-white">
              {selectedParcel.zone_code || "—"}
            </h2>

            <p className="mt-1 text-sm text-slate-300">
              {selectedParcel.land_desc || "Classification unavailable"}
            </p>
          </div>
        </div>

        {/* Property details */}
        <section>
          <h3 className="mb-3 text-sm font-semibold text-white">
            Property Details
          </h3>

          <div className="divide-y divide-white/[0.07]">
            {details.map((detail) => {
              const Icon = detail.icon;

              return (
                <div
                  key={detail.label}
                  className="flex items-center justify-between gap-3 py-3"
                >
                  <div className="flex items-center gap-2 text-slate-400">
                    <Icon className="h-4 w-4 shrink-0" />
                    <span className="text-xs">{detail.label}</span>
                  </div>

                  <span className="max-w-[55%] truncate text-right text-xs font-medium text-slate-200">
                    {detail.value || "—"}
                  </span>
                </div>
              );
            })}
          </div>
        </section>

        {/* AI information */}
        <div className="rounded-xl border border-cyan-400/20 bg-cyan-400/[0.05] p-3">
          <div className="flex items-center gap-2">
            <Sparkles className="h-4 w-4 text-cyan-400" />
            <p className="text-xs font-semibold text-cyan-300">
              Want to know more?
            </p>
          </div>

          <p className="mt-2 text-xs leading-relaxed text-slate-400">
            Explore applicable zoning regulations, development restrictions, and
            permit requirements for this property.
          </p>
        </div>
      </CardContent>
    </Card>
  );
}
