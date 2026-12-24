import { Badge } from "@/components/ui/badge";
import type { ChunkItem } from "@/lib/types";

export function ChunkInspector({ chunks }: { chunks: ChunkItem[] }) {
  if (chunks.length === 0) {
    return (
      <div className="rounded-xl border border-[#E5E7EB] bg-[#F8FAFC] p-8 text-center text-sm text-[#64748B]">
        No indexed chunks available yet.
      </div>
    );
  }

  return (
    <div className="space-y-3">
      {chunks.map((chunk) => (
        <div key={chunk.id} className="rounded-xl border border-[#E5E7EB] bg-white p-4">
          <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
            <div className="flex flex-wrap items-center gap-2">
              <Badge tone="blue">Chunk #{chunk.chunk_index}</Badge>
              <Badge tone="neutral">Page {chunk.page_number}</Badge>
              {chunk.section_title ? <Badge tone="neutral">{chunk.section_title}</Badge> : null}
            </div>
            <span className="text-[11px] text-[#64748B]">
              {chunk.token_count} est. tokens · ID {chunk.id.slice(0, 8)}
            </span>
          </div>
          <p className="text-sm text-[#111827] whitespace-pre-wrap leading-relaxed">
            {chunk.content}
          </p>
        </div>
      ))}
    </div>
  );
}
