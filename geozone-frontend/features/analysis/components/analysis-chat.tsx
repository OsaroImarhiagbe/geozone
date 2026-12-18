"use client";

import { ScrollArea } from "@/components/ui/scroll-area";
import { Skeleton } from "@/components/ui/skeleton";
import ChatInput from "./ai-chat-input";
import AnalysisCard from "@/features/analysis/components/analysis-card";

interface AnalysisChatProp {
  analysis: any;
  isPending: boolean;
  error: any;
}

export default function AnalysisChat({
  analysis,
  isPending,
  error,
}: AnalysisChatProp) {
  return (
    <div className="flex h-full min-h-0 flex-col overflow-hidden rounded-xl border border-slate-800 bg-[#111B2B] text-slate-100">
      {/* Chat messages */}
      <ScrollArea className="min-h-0 flex-1">
        <div role="log" aria-live="polite" className="space-y-5 p-4">
          {/* Assistant message */}
          <div className="flex items-start gap-3">
            <div className="min-w-0 flex-1 space-y-3">
              <div className="text-sm font-semibold text-slate-200">
                Munora AI
              </div>

              {error ? (
                <p role="alert" className="text-sm text-destructive">
                  {error.message}
                </p>
              ) : isPending && !analysis ? (
                <div className="space-y-3 rounded-xl border border-slate-800 bg-slate-900/40 p-4">
                  <Skeleton className="h-4 w-3/4 bg-slate-700/60" />
                  <Skeleton className="h-4 w-full bg-slate-700/60" />
                  <Skeleton className="h-4 w-5/6 bg-slate-700/60" />
                  <Skeleton className="h-24 w-full bg-slate-700/60" />
                </div>
              ) : analysis ? (
                <AnalysisCard data={analysis} />
              ) : (
                <p className="text-sm leading-relaxed text-slate-400">
                  Select a parcel and generate an analysis to get started.
                </p>
              )}
            </div>
          </div>
        </div>
      </ScrollArea>

      {/* Chat input */}
      <div className="shrink-0 border-t border-slate-800 bg-[#111B2B] p-3">
        <ChatInput />
      </div>
    </div>
  );
}
