"use client";
import { useState, useMemo } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import {
  Search,
  Sparkles,
  Clock,
  ArrowRight,
  FileText,
  Headset,
  Award,
  BookOpen,
  History,
  Compass,
  MapPin,
  MessageSquare,
  ExternalLink,
} from "lucide-react";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

import MapPreview from "@/features/dashboard/components/map";
import QuickAction from "@/features/dashboard/components/quick-action";
import AnalysisChat from "@/features/analysis/components/analysis-chat";
import { useAuthStore } from "@/features/auth/store/useAuthStore";
import { useSelectedParcels } from "@/features/dashboard/store/useDashboardStore";

export default function DashboardScreen() {
  const router = useRouter();
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);

  const [searchQuery, setSearchQuery] = useState("");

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

  const handleSearch = (e: React.SubmitEvent) => {
    e.preventDefault();

    const query = searchQuery.trim();
    if (!query) return;

    // Route address/parcel searches to the Map Explorer.
    router.push(`/map?search=${encodeURIComponent(query)}`);
  };

  return (
    <main className="flex min-h-screen w-full flex-1 flex-col bg-[#0B1220] text-slate-100">
      <div className="flex w-full flex-1 flex-col gap-7 p-4 lg:p-6 xl:p-8">
        {/* City Hero */}
        <section
          className="relative isolate min-h-[360px] w-full overflow-hidden rounded-2xl border border-white/10 bg-cover bg-center"
          style={{
            backgroundImage: `
              linear-gradient(
                90deg,
                rgba(7, 15, 31, 0.97) 0%,
                rgba(7, 15, 31, 0.88) 38%,
                rgba(7, 15, 31, 0.48) 72%,
                rgba(7, 15, 31, 0.30) 100%
              ),
              linear-gradient(
                0deg,
                rgba(7, 15, 31, 0.75),
                transparent 65%
              ),
              url('/images/alexandria-waterfront.jpg')
            `,
          }}
        >
          <div className="absolute right-5 top-5 z-20">
            {!isAuthenticated && (
              <Button
                variant="outline"
                className="rounded-full border-white/20 bg-slate-950/40 text-white backdrop-blur-md hover:bg-white/10 hover:text-white"
              >
                <Link href="/sign-in">Sign In</Link>
              </Button>
            )}
          </div>

          <div className="relative z-10 flex min-h-[360px] max-w-4xl flex-col justify-center px-6 py-14 sm:px-10 lg:px-12">
            <div className="mb-5 inline-flex w-fit items-center gap-2 rounded-full border border-cyan-300/25 bg-cyan-400/10 px-3 py-1.5 backdrop-blur-md">
              <Sparkles className="h-4 w-4 text-cyan-300" />
              <span className="text-xs font-semibold tracking-wide text-cyan-200">
                AI-POWERED MUNICIPAL INTELLIGENCE
              </span>
            </div>

            <h1 className="max-w-3xl text-4xl font-bold leading-[1.12] tracking-tight text-white sm:text-5xl lg:text-6xl">
              Understand Your City.
              <br />
              <span className="text-emerald-400">Make Smarter</span> Decisions.
            </h1>

            <p className="mt-5 max-w-xl text-sm leading-relaxed text-slate-200 sm:text-base">
              Explore properties, understand zoning regulations, research
              permits, and access local government information in one place.
            </p>

            <form
              onSubmit={handleSearch}
              className="mt-7 flex flex-col gap-2 rounded-full bg-white p-2 shadow-2xl shadow-black/30 sm:flex-row sm:items-center"
            >
              <div className="flex min-w-0 flex-1 items-center gap-3 px-3">
                <Search className="h-5 w-5 shrink-0 text-slate-500" />
                <Input
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Search an address or parcel..."
                  className="h-11 border-0 bg-transparent text-sm text-slate-900 shadow-none placeholder:text-slate-400 focus-visible:ring-0"
                />
              </div>

              <Button
                type="submit"
                disabled={!searchQuery.trim()}
                className="h-11 shrink-0 rounded-full bg-emerald-400 px-5 font-semibold text-slate-950 hover:bg-emerald-300"
              >
                <Search className="mr-2 h-4 w-4" />
                Search Properties
              </Button>
            </form>
          </div>
        </section>

        {/* Dashboard Greeting */}
        <header className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-xl font-bold text-white">
              {isAuthenticated ? "Welcome back, Emmanuel" : "Explore Your City"}
            </h2>
            <p className="mt-1 text-sm text-slate-400">
              Explore local information and get insights powered by AI.
            </p>
          </div>

          <div className="flex items-center gap-2 rounded-full border border-emerald-400/20 bg-emerald-400/5 px-3 py-2">
            <span className="h-2 w-2 rounded-full bg-emerald-400" />
            <span className="text-xs font-medium text-emerald-300">
              Alexandria, VA
            </span>
          </div>
        </header>

        {/* Quick Actions */}
        <section>
          <div className="mb-3">
            <h2 className="text-base font-semibold text-white">
              Explore GeoZone
            </h2>
          </div>

          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 xl:grid-cols-5">
            <QuickAction
              icon={Compass}
              title="Explore the Map"
              description="View parcels and zoning districts"
              href="/map"
              color="blue"
            />

            <QuickAction
              icon={BookOpen}
              title="Zoning & Codes"
              description="Find zoning rules and regulations"
              href="/zoning"
              color="green"
            />

            <QuickAction
              icon={FileText}
              title="Permits"
              description="Find requirements and application guidance"
              href="/permits"
              color="purple"
            />

            <QuickAction
              icon={Headset}
              title="311 Services"
              description="Report issues and request services"
              href="/services"
              color="orange"
            />

            <QuickAction
              icon={Award}
              title="Licenses"
              description="Find and manage licenses"
              href="/licenses"
              color="cyan"
            />
          </div>
        </section>

        {/* AI Parcel Workspace */}
        <section className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <div className="flex items-center gap-2">
                <Sparkles className="h-5 w-5 text-cyan-300" />
                <h2 className="text-lg font-semibold text-white">
                  AI Parcel Workspace
                </h2>
              </div>
              <p className="mt-1 text-sm text-slate-400">
                Select a property to generate an AI-powered zoning analysis.
              </p>
            </div>

            <Button
              variant="outline"
              size="sm"
              className="border-white/10 bg-white/5 text-slate-200 hover:bg-white/10 hover:text-white"
            >
              <Link href="/map" className="flex flex-row items-center">
                Open Map Explorer
                <ExternalLink className="ml-2 h-3.5 w-3.5" />
              </Link>
            </Button>
          </div>

          <div className="grid min-w-0 grid-cols-1 gap-5 xl:grid-cols-[minmax(320px,0.85fr)_minmax(0,1.35fr)]">
            {/* Map Preview */}
            <Card className="min-w-0 gap-0 overflow-hidden rounded-xl border-white/10 bg-[#111B2B] py-0 text-slate-100 shadow-none">
              <CardHeader className="border-b border-white/10 px-4 py-4">
                <div className="flex items-center justify-between gap-2">
                  <CardTitle className="flex items-center gap-2 text-base">
                    <Compass className="h-4 w-4 text-cyan-300" />
                    Property Explorer
                  </CardTitle>
                  <span className="text-xs text-slate-500">
                    Select a parcel
                  </span>
                </div>
              </CardHeader>

              <CardContent className="min-w-0 p-0">
                <MapPreview mode="preview" />
              </CardContent>

              <div className="border-t border-white/10 px-4 py-3">
                {selectedParcel ? (
                  <div className="flex items-start gap-3">
                    <div className="mt-0.5 rounded-lg bg-cyan-400/10 p-2">
                      <MapPin className="h-4 w-4 text-cyan-300" />
                    </div>
                    <div className="min-w-0">
                      <p className="text-xs text-slate-400">
                        Selected property
                      </p>
                      <p className="truncate text-sm font-medium text-white">
                        {selectedParcel.address || "Selected parcel"}
                      </p>
                      <p className="mt-1 truncate text-xs text-slate-500">
                        Parcel ID: {selectedParcel.pid}
                      </p>
                    </div>
                  </div>
                ) : (
                  <div className="flex items-start gap-3">
                    <div className="mt-0.5 rounded-lg bg-white/5 p-2">
                      <MapPin className="h-4 w-4 text-slate-400" />
                    </div>
                    <div>
                      <p className="text-sm font-medium text-white">
                        No property selected
                      </p>
                      <p className="mt-1 text-xs text-slate-400">
                        Select a parcel on the map to start an analysis.
                      </p>
                    </div>
                  </div>
                )}

                <Button
                  className="mt-4 w-full border-white/10 bg-white/5 text-slate-200 hover:bg-white/10 hover:text-white"
                  variant="outline"
                >
                  <Link
                    href="/map"
                    className="flex flex-row items-center justify-center"
                  >
                    Explore Full Map
                    <ArrowRight className="ml-2 h-4 w-4" />
                  </Link>
                </Button>
              </div>
            </Card>

            {/* Streaming AI Analysis */}
            <Card className="flex min-h-[620px] min-w-0 flex-col gap-0 overflow-hidden rounded-xl border-cyan-400/20 bg-[#111B2B] py-0 text-slate-100 shadow-none">
              <CardHeader className="border-b border-white/10 px-5 py-4">
                <div className="flex items-center justify-between gap-3">
                  <div className="flex items-center gap-3">
                    <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-cyan-400/10">
                      <Sparkles className="h-5 w-5 text-cyan-300" />
                    </div>
                    <div>
                      <CardTitle className="text-base text-white">
                        GeoZone AI
                      </CardTitle>
                      <p className="mt-1 text-xs text-slate-400">
                        Parcel analysis and follow-up questions
                      </p>
                    </div>
                  </div>

                  <div className="flex items-center gap-1.5 rounded-full border border-emerald-400/20 bg-emerald-400/5 px-2.5 py-1">
                    <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
                    <span className="text-[11px] font-medium text-emerald-300">
                      AI Assistant
                    </span>
                  </div>
                </div>
              </CardHeader>

              <CardContent className="flex min-h-0 flex-1 flex-col p-0">
                {selectedParcel ? (
                  <AnalysisChat
                    key={selectedParcel.pid}
                    // parcelId={selectedParcel.parcel_id}
                    // baseUrl={analysisBaseUrl}
                    // getToken={getToken}
                    // onSave={onSaveAnalysis}
                  />
                ) : (
                  <div className="flex min-h-[560px] flex-1 flex-col items-center justify-center px-6 py-10 text-center">
                    <div className="mb-5 flex h-16 w-16 items-center justify-center rounded-2xl border border-cyan-400/20 bg-cyan-400/10">
                      <MessageSquare className="h-7 w-7 text-cyan-300" />
                    </div>

                    <h3 className="text-lg font-semibold text-white">
                      Start with a property
                    </h3>

                    <p className="mt-2 max-w-sm text-sm leading-relaxed text-slate-400">
                      Select a parcel from the map and GeoZone AI will analyze
                      its zoning regulations, permitted uses, development
                      standards, overlays, and more.
                    </p>

                    <div className="mt-6 grid w-full max-w-sm grid-cols-1 gap-2 text-left sm:grid-cols-2">
                      {[
                        "What can I build here?",
                        "What are the height limits?",
                        "Are there historic overlays?",
                        "What are the setbacks?",
                      ].map((question) => (
                        <div
                          key={question}
                          className="rounded-lg border border-white/10 bg-white/[0.03] px-3 py-2.5 text-xs text-slate-400"
                        >
                          <Sparkles className="mb-2 h-3.5 w-3.5 text-cyan-300" />
                          {question}
                        </div>
                      ))}
                    </div>

                    <Button className="mt-6 bg-emerald-400 font-semibold text-slate-950 hover:bg-emerald-300">
                      <Link href="/map" className="flex flex-row items-center">
                        Select a Property
                        <ArrowRight className="ml-2 h-4 w-4" />
                      </Link>
                    </Button>
                  </div>
                )}
              </CardContent>
            </Card>
          </div>
        </section>

        {/* Recent Activity */}
        <section>
          <Card className="gap-0 rounded-xl border-white/10 bg-[#111B2B] py-0 text-slate-100 shadow-none">
            <CardHeader className="flex flex-row items-center justify-between border-b border-white/10 px-4 py-4">
              <CardTitle className="flex items-center gap-2 text-base font-semibold">
                <History className="h-5 w-5 text-slate-300" />
                Recent Activity
              </CardTitle>

              <Button
                variant="link"
                size="sm"
                className="h-auto p-0 text-xs text-cyan-400"
              >
                <Link href="/projects">
                  View All <ArrowRight className="ml-1 h-3 w-3" />
                </Link>
              </Button>
            </CardHeader>

            <CardContent className="flex min-h-[180px] flex-col items-center justify-center px-6 py-8 text-center">
              <div className="mb-3 flex h-12 w-12 items-center justify-center rounded-full bg-white/5">
                <Clock className="h-5 w-5 text-slate-400" />
              </div>

              <h3 className="text-sm font-semibold text-white">
                Your activity will appear here
              </h3>

              <p className="mt-2 max-w-md text-xs leading-relaxed text-slate-400">
                Your recent property searches, saved parcels, and AI analyses
                will be organized here.
              </p>
            </CardContent>
          </Card>
        </section>

        <footer className="flex flex-wrap items-center justify-between gap-2 border-t border-white/[0.07] py-4 text-xs text-slate-500">
          <span>GeoZone · AI-Powered Municipal Intelligence</span>
          <span>Alexandria, Virginia</span>
        </footer>
      </div>
    </main>
  );
}
