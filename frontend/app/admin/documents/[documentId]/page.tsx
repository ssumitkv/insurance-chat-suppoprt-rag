"use client";

import { ArrowLeft, FileText } from "lucide-react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useState } from "react";

import { ChunkInspector } from "@/components/admin/chunk-inspector";
import { PdfViewerModal } from "@/components/admin/pdf-viewer";
import { ProcessingStatus } from "@/components/admin/processing-status";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  useDocumentChunks,
  useDocumentDetail,
  useDocumentMutations,
} from "@/hooks/use-documents";
import { cn, formatBytes, formatDate } from "@/lib/utils";

type Tab = "overview" | "text" | "chunks" | "history";

export default function DocumentDetailPage() {
  const { documentId } = useParams<{ documentId: string }>();
  const [tab, setTab] = useState<Tab>("overview");
  const [showPdf, setShowPdf] = useState(false);

  const { data: doc, isLoading, refetch } = useDocumentDetail(documentId);
  const { data: chunksData } = useDocumentChunks(documentId);
  const { publish, reprocess, toggleActive } = useDocumentMutations();

  if (isLoading || !doc) {
    return <p className="text-sm text-[#64748B]">Loading document details...</p>;
  }

  return (
    <div className="space-y-6 max-w-5xl">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <Link
            href="/admin/documents"
            className="inline-flex items-center gap-1 text-xs text-[#64748B] hover:text-[#111827] mb-2"
          >
            <ArrowLeft className="h-3.5 w-3.5" />
            Back to Documents
          </Link>
          <div className="flex items-center gap-2.5 flex-wrap">
            <h1 className="text-xl font-semibold text-[#111827]">{doc.name}</h1>
            <ProcessingStatus status={doc.status} />
            {doc.is_published ? <Badge tone="blue">Published</Badge> : null}
          </div>
          <p className="text-xs text-[#64748B] mt-1">
            {doc.file_name} · {formatBytes(doc.file_size)} · Version {doc.version}
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Button variant="outline" onClick={() => setShowPdf(true)}>
            <FileText className="h-4 w-4" />
            PDF Preview
          </Button>
          <Button
            variant="outline"
            onClick={() => reprocess.mutate(doc.id, { onSuccess: () => void refetch() })}
          >
            Reprocess
          </Button>
          <Button
            variant="outline"
            onClick={() =>
              toggleActive.mutate(
                { id: doc.id, is_active: !doc.is_active },
                { onSuccess: () => void refetch() }
              )
            }
          >
            {doc.is_active ? "Deactivate" : "Activate"}
          </Button>
          {doc.status === "READY" && !doc.is_published ? (
            <Button onClick={() => publish.mutate(doc.id, { onSuccess: () => void refetch() })}>
              Publish
            </Button>
          ) : null}
        </div>
      </div>

      <div className="flex gap-1 border-b border-[#E5E7EB]">
        {(
          [
            ["overview", "Overview"],
            ["text", "Extracted Text"],
            ["chunks", `Chunks (${doc.chunk_count})`],
            ["history", "Processing History"],
          ] as [Tab, string][]
        ).map(([id, label]) => (
          <button
            key={id}
            type="button"
            onClick={() => setTab(id)}
            className={cn(
              "px-4 py-2.5 text-sm font-medium border-b-2 transition-colors",
              tab === id
                ? "border-[#2563EB] text-[#2563EB]"
                : "border-transparent text-[#64748B] hover:text-[#111827]"
            )}
          >
            {label}
          </button>
        ))}
      </div>

      {tab === "overview" ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 rounded-xl border border-[#E5E7EB] bg-white p-5 text-sm">
          <div>
            <p className="text-xs text-[#64748B]">Category</p>
            <p className="font-medium text-[#111827]">{doc.category}</p>
          </div>
          <div>
            <p className="text-xs text-[#64748B]">Document Type</p>
            <p className="font-medium text-[#111827]">{doc.document_type}</p>
          </div>
          <div>
            <p className="text-xs text-[#64748B]">Effective From</p>
            <p className="font-medium text-[#111827]">{formatDate(doc.effective_from)}</p>
          </div>
          <div>
            <p className="text-xs text-[#64748B]">Effective To</p>
            <p className="font-medium text-[#111827]">{formatDate(doc.effective_to)}</p>
          </div>
          <div>
            <p className="text-xs text-[#64748B]">Page Count</p>
            <p className="font-medium text-[#111827]">{doc.page_count ?? "—"}</p>
          </div>
          <div>
            <p className="text-xs text-[#64748B]">Checksum (SHA-256)</p>
            <p className="font-mono text-xs text-[#475569] truncate">{doc.checksum}</p>
          </div>
        </div>
      ) : null}

      {tab === "text" ? (
        <div className="rounded-xl border border-[#E5E7EB] bg-white p-5">
          <pre className="whitespace-pre-wrap text-xs font-mono text-[#111827] max-h-[60vh] overflow-y-auto">
            {doc.extracted_text || "No extracted text available yet."}
          </pre>
        </div>
      ) : null}

      {tab === "chunks" ? <ChunkInspector chunks={chunksData?.items ?? []} /> : null}

      {tab === "history" ? (
        <div className="space-y-3">
          {doc.jobs.map((job) => (
            <div key={job.id} className="rounded-xl border border-[#E5E7EB] bg-white p-4 text-sm">
              <div className="flex items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <ProcessingStatus status={job.status} />
                  <span className="text-xs text-[#64748B]">Stage: {job.stage}</span>
                  <span className="text-xs text-[#64748B]">Attempt #{job.attempt_count}</span>
                </div>
                <span className="text-xs text-[#64748B]">{formatDate(job.created_at)}</span>
              </div>
              {job.error_message ? (
                <p className="mt-2 rounded bg-red-50 px-3 py-2 text-xs text-red-700 font-mono">
                  {job.error_message}
                </p>
              ) : null}
            </div>
          ))}
        </div>
      ) : null}

      {showPdf ? (
        <PdfViewerModal
          documentId={doc.id}
          documentName={doc.name}
          admin
          onClose={() => setShowPdf(false)}
        />
      ) : null}
    </div>
  );
}
