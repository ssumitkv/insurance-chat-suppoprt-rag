import { Badge } from "@/components/ui/badge";
import type { DocumentStatus } from "@/lib/types";

export function ProcessingStatus({ status }: { status: DocumentStatus | string }) {
  const tone =
    status === "READY"
      ? "green"
      : status === "FAILED"
        ? "red"
        : status === "ARCHIVED"
          ? "neutral"
          : ["EXTRACTING", "CHUNKING", "EMBEDDING", "INDEXING", "UPLOADED"].includes(status)
            ? "amber"
            : "blue";
  return <Badge tone={tone}>{status}</Badge>;
}
