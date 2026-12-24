"use client";

import { FileText } from "lucide-react";

import type { MessageSource } from "@/lib/types";

export function SourceCitations({
  sources,
  onSelectSource,
}: {
  sources: MessageSource[];
  onSelectSource: (source: MessageSource) => void;
}) {
  if (!sources.length) return null;

  return (
    <div className="mt-3 pt-3 border-t border-[#E5E7EB]">
      <p className="text-[11px] font-semibold uppercase tracking-wide text-[#64748B] mb-2">
        Sources
      </p>
      <div className="flex flex-wrap gap-2">
        {sources.map((src, idx) => (
          <button
            key={`${src.chunk_id}-${idx}`}
            type="button"
            onClick={() => onSelectSource(src)}
            className="group flex items-start gap-2 rounded-lg border border-[#E5E7EB] bg-[#F8FAFC] px-3 py-1.5 text-left text-xs hover:border-[#2563EB]/40 hover:bg-blue-50/50 transition-colors"
          >
            <FileText className="h-3.5 w-3.5 mt-0.5 text-[#2563EB] shrink-0" />
            <div className="min-w-0">
              <div className="font-medium text-[#111827] truncate max-w-[240px]">
                [{idx + 1}] {src.document_name} — Page {src.page_number}
              </div>
              {src.section_title ? (
                <div className="text-[11px] text-[#64748B] truncate max-w-[240px]">
                  {src.section_title}
                </div>
              ) : null}
            </div>
          </button>
        ))}
      </div>
    </div>
  );
}
