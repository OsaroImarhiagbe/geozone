"use client";

import { useRef, useEffect, useState, useMemo } from "react";
import Link from "next/link";
import mapboxgl from "mapbox-gl";
import "mapbox-gl/dist/mapbox-gl.css";

import { ArrowUpRight, MapPin } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

import {
  useDashboardStore,
  useSelectedParcels,
} from "../store/useDashboardStore";
import { useGetParcels } from "../hooks/useDashboard";
import { zoneFillExpression } from "@/lib/zone-colors";
import ZoneLegend from "@/features/dashboard/components/dashboard-zone-legend";

const key = process.env.NEXT_PUBLIC_MAP_BOX_KEY ?? "";

interface MapProps {
  mode?: "preview" | "full";
}

export default function Map({ mode = "full" }: MapProps) {
  const mapRef = useRef<mapboxgl.Map | null>(null);
  const mapContainerRef = useRef<HTMLDivElement | null>(null);
  const [mapLoaded, setMapLoaded] = useState(false);

  const min_lng = useDashboardStore((s) => s.min_lng);
  const min_lat = useDashboardStore((s) => s.min_lat);
  const max_lng = useDashboardStore((s) => s.max_lng);
  const max_lat = useDashboardStore((s) => s.max_lat);

  const setMinLng = useDashboardStore((s) => s.setMinLng);
  const setMinLat = useDashboardStore((s) => s.setMinLat);
  const setMaxLng = useDashboardStore((s) => s.setMaxLng);
  const setMaxLat = useDashboardStore((s) => s.setMaxLat);

  const parcels = useSelectedParcels((s) => s.parcels);

  const selectedPids = useMemo(() => parcels.map((p) => p.pid), [parcels]);

  const { data: parcelData } = useGetParcels(
    min_lng,
    min_lat,
    max_lng,
    max_lat,
  );

  useEffect(() => {
    const container = mapContainerRef.current;
    if (!container) return;

    const map = new mapboxgl.Map({
      accessToken: key,
      container,
      style: "mapbox://styles/mapbox/standard",
      center: [-77.0469, 38.8048],
      zoom: mode === "preview" ? 14 : 15,
      pitch: mode === "preview" ? 0 : 45,
    });

    mapRef.current = map;

    if (mode === "full") {
      map.addControl(
        new mapboxgl.NavigationControl({ visualizePitch: true }),
        "bottom-right",
      );

      map.addControl(
        new mapboxgl.ScaleControl({ unit: "imperial" }),
        "bottom-right",
      );
    }

    const syncBounds = () => {
      const bounds = map.getBounds();
      if (!bounds) return;

      setMinLng(bounds.getWest());
      setMinLat(bounds.getSouth());
      setMaxLng(bounds.getEast());
      setMaxLat(bounds.getNorth());
    };

    map.on("load", () => {
      map.addSource("alexandria", {
        type: "geojson",
        data: {
          type: "FeatureCollection",
          features: [],
        },
      });

      map.addLayer({
        id: "parcels-fill",
        type: "fill",
        source: "alexandria",
        slot: "top",
        minzoom: 14,
        paint: {
          "fill-opacity": 0.6,
          "fill-color": zoneFillExpression,
        },
      });

      map.addLayer({
        id: "parcels-outline",
        type: "line",
        source: "alexandria",
        slot: "top",
        minzoom: 14,
        paint: {
          "line-color": "#64748b",
          "line-width": 1,
        },
      });

      map.addLayer({
        id: "parcels-selected",
        type: "line",
        source: "alexandria",
        slot: "top",
        minzoom: 14,
        filter: ["in", ["get", "pid"], ["literal", []]],
        paint: {
          "line-color": "#22d3ee",
          "line-width": 3,
        },
      });

      setMapLoaded(true);
      syncBounds();

      map.on("mouseenter", "parcels-fill", () => {
        map.getCanvas().style.cursor = "pointer";
      });

      map.on("mouseleave", "parcels-fill", () => {
        map.getCanvas().style.cursor = "";
      });

      map.on("click", "parcels-fill", (e) => {
        if (!e.features?.length) return;

        const props = e.features[0].properties;
        if (!props) return;

        useSelectedParcels.getState().toggle({
          parcel_id: props.parcel_id,
          pid: String(props.pid),
          address: props.address,
          zone_code: props.zone_code,
          land_desc: props.land_desc,
          land_sf: Number(props.land_sf),
        });
      });
    });

    map.on("moveend", syncBounds);

    // Keep Mapbox dimensions synchronized with its container.
    const resizeObserver = new ResizeObserver(() => {
      map.resize();
    });

    resizeObserver.observe(container);

    return () => {
      resizeObserver.disconnect();
      map.remove();
      mapRef.current = null;
      setMapLoaded(false);
    };
  }, [mode, setMaxLat, setMaxLng, setMinLat, setMinLng]);

  // Update GeoJSON whenever the viewport query changes.
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapLoaded || !parcelData) return;

    const source = map.getSource("alexandria") as
      | mapboxgl.GeoJSONSource
      | undefined;

    source?.setData(parcelData);
  }, [parcelData, mapLoaded]);

  // Highlight selected parcels.
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapLoaded) return;

    map.setFilter("parcels-selected", [
      "in",
      ["get", "pid"],
      ["literal", selectedPids],
    ]);
  }, [mapLoaded, selectedPids]);

  const mapContent = <div ref={mapContainerRef} className="h-full w-full" />;

  if (mode === "preview") {
    return (
      <Card className="gap-0 overflow-hidden rounded-xl border-white/10 bg-[#111B2B] py-0 text-slate-100 shadow-none">
        <CardHeader className="flex flex-row items-center justify-between border-b border-white/10 px-4 py-3">
          <CardTitle className="flex items-center gap-2 text-base font-semibold">
            <MapPin className="h-4 w-4 text-cyan-400" />
            Explore Alexandria
          </CardTitle>

          <Button
            variant="link"
            size="sm"
            className="h-auto p-0 text-xs text-cyan-400"
          >
            <Link href="/map" className="flex flex-row items-center">
              View Map <ArrowUpRight className="ml-1 h-3 w-3" />
            </Link>
          </Button>
        </CardHeader>

        <CardContent className="relative h-[280px] p-0">
          {mapContent}

          <div className="absolute bottom-3 left-3 rounded-lg border border-white/10 bg-[#0B1220]/90 px-3 py-2 text-xs text-slate-300 backdrop-blur-md">
            <span className="mr-2 inline-block h-2 w-2 rounded-full bg-emerald-400" />
            Alexandria, VA
          </div>

          <div className="absolute right-3 top-3">
            <ZoneLegend />
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <div className="relative h-full min-h-0 min-w-0 overflow-hidden bg-[#0B1220]">
      {mapContent}

      {/* Map location indicator */}
      <div className="pointer-events-none absolute left-4 top-25 z-10 flex items-center gap-2 rounded-lg border border-white/10 bg-[#0B1220]/90 px-3 py-2 text-xs text-slate-300 backdrop-blur-md">
        <span className="h-2 w-2 rounded-full bg-emerald-400" />
        Alexandria, VA · Parcel Layer
      </div>

      {/* Map legend */}
      <div className="absolute bottom-5 left-5 z-10">
        <ZoneLegend />
      </div>
    </div>
  );
}
