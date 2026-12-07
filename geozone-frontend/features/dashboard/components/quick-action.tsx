"use client";

import Link from "next/link";
import { ArrowRight } from "lucide-react";
import type { LucideIcon } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";

interface QuickActionProps {
  icon: LucideIcon;
  title: string;
  description: string;
  href?: string;
  color?: "blue" | "green" | "purple" | "orange" | "cyan";
}

const colors = {
  blue: "bg-blue-500/15 text-blue-400",
  green: "bg-emerald-500/15 text-emerald-400",
  purple: "bg-purple-500/15 text-purple-400",
  orange: "bg-orange-500/15 text-orange-400",
  cyan: "bg-cyan-500/15 text-cyan-400",
};

export default function QuickAction({
  icon: Icon,
  title,
  description,
  href,
  color = "cyan",
}: QuickActionProps) {
  return (
    <Link href={href || ""} className="group block">
      <Card className="h-full rounded-xl border-white/10 bg-[#111B2B] py-0 text-slate-100 shadow-none transition-all duration-200 hover:-translate-y-0.5 hover:border-cyan-400/30 hover:bg-[#172438]">
        <CardContent className="flex min-h-[108px] items-center gap-3 p-4">
          <div
            className={`flex h-12 w-12 shrink-0 items-center justify-center rounded-xl ${colors[color]}`}
          >
            <Icon className="h-5 w-5" />
          </div>

          <div className="min-w-0 flex-1">
            <h3 className="text-sm font-semibold text-white">{title}</h3>
            <p className="mt-1 text-xs leading-relaxed text-slate-400">
              {description}
            </p>
          </div>

          <ArrowRight className="h-4 w-4 shrink-0 text-slate-500 transition-transform group-hover:translate-x-1 group-hover:text-cyan-400" />
        </CardContent>
      </Card>
    </Link>
  );
}
