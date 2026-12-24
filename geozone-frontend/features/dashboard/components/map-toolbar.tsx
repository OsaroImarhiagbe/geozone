"use client";

import { FormEvent } from "react";
import { Search, type LucideIcon } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Separator } from "@/components/ui/separator";
import {
  Tooltip,
  TooltipContent,
  TooltipProvider,
  TooltipTrigger,
} from "@/components/ui/tooltip";

export type ToolbarAction = {
  id: string;
  label: string;
  icon: LucideIcon;
  onClick: () => void;
  /** Set for toggle buttons; leave undefined for one-off actions. */
  active?: boolean;
  disabled?: boolean;
};

type MapToolbarProps = {
  query: string;
  onQueryChange: (value: string) => void;
  onSearch: (value: string) => void;
  actions: ToolbarAction[];
};

export default function MapToolbar({
  query,
  onQueryChange,
  onSearch,
  actions,
}: MapToolbarProps) {
  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const value = query.trim();
    if (value) onSearch(value);
  };

  return (
    <TooltipProvider>
      <div className="pointer-events-auto flex w-full items-center gap-1 rounded-xl border bg-background/95 p-2 shadow-lg backdrop-blur-md sm:w-auto">
        <form
          role="search"
          onSubmit={handleSubmit}
          className="flex min-w-0 flex-1 items-center gap-1"
        >
          <Button
            type="submit"
            size="icon"
            variant="ghost"
            className="h-9 w-9 shrink-0 cursor-pointer"
            aria-label="Search"
          >
            <Search className="h-4 w-4" />
          </Button>
          <Input
            type="search"
            value={query}
            onChange={(event) => onQueryChange(event.target.value)}
            placeholder="Search address or parcel ID"
            aria-label="Search address or parcel ID"
            className="h-9 min-w-0 sm:w-64 lg:w-80"
          />
        </form>

        <Separator orientation="vertical" className="mx-1 !h-6" />

        <div
          role="group"
          aria-label="Map tools"
          className="flex shrink-0 gap-1"
        >
          {actions.map(
            ({ id, label, icon: Icon, onClick, active, disabled }) => (
              <Tooltip key={id}>
                <TooltipTrigger>
                  {/* The span keeps the tooltip working on disabled buttons. */}
                  <span className="inline-flex">
                    <Button
                      type="button"
                      size="icon"
                      variant={active ? "default" : "ghost"}
                      className="h-9 w-9 cursor-pointer"
                      aria-label={label}
                      aria-pressed={active}
                      disabled={disabled}
                      onClick={onClick}
                    >
                      <Icon className="h-4 w-4" />
                    </Button>
                  </span>
                </TooltipTrigger>
                <TooltipContent>{label}</TooltipContent>
              </Tooltip>
            ),
          )}
        </div>
      </div>
    </TooltipProvider>
  );
}
