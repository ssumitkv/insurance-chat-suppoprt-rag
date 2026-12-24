"use client";

import type { StreamStage } from "@/lib/types";

const labels: Record<StreamStage, string> = {
  REWRITING_QUERY: "Understanding your question...",
  RETRIEVING: "Searching policy documents...",
  GENERATING: "Drafting grounded response...",
};

export function StreamingIndicator({ stage }: { stage: StreamStage | null }) {
  const label = stage ? labels[stage] : "Thinking...";
  return (
    <div className="flex items-center gap-2 text-xs text-[#64748B] py-1">
      <span className="inline-flex gap-1">
        <span className="h-1.5 w-1.5 rounded-full bg-[#2563EB] animate-bounce [animation-delay:-0.2s]" />
        <span className="h-1.5 w-1.5 rounded-full bg-[#2563EB] animate-bounce [animation-delay:-0.1s]" />
        <span className="h-1.5 w-1.5 rounded-full bg-[#2563EB] animate-bounce" />
      </span>
      <span>{label}</span>
    </div>
  );
}
