"use client";

import { ExternalLink, X } from "lucide-react";
import { useEffect, useState } from "react";

import { fetchProtectedPdfBlobUrl } from "@/lib/api-client";

export function PdfViewerModal({
  documentId,
  documentName,
  pageNumber = 1,
  admin = false,
  onClose,
}: {
  documentId: string;
  documentName: string;
  pageNumber?: number;
  admin?: boolean;
  onClose: () => void;
}) {
  const [url, setUrl] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    let blobUrl: string | null = null;
    fetchProtectedPdfBlobUrl(documentId, admin)
      .then((u) => {
        if (!active) {
          URL.revokeObjectURL(u);
          return;
        }
        blobUrl = u;
        setUrl(`${u}#page=${pageNumber}`);
      })
      .catch((err) => {
        if (active) setError(err instanceof Error ? err.message : "Failed to load PDF");
      });
    return () => {
      active = false;
      if (blobUrl) URL.revokeObjectURL(blobUrl);
    };
  }, [documentId, pageNumber, admin]);

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
      <div className="flex h-[85vh] w-full max-w-5xl flex-col rounded-xl border border-[#E5E7EB] bg-white shadow-xl overflow-hidden">
        <div className="flex items-center justify-between border-b border-[#E5E7EB] px-4 py-3">
          <div className="min-w-0">
            <h2 className="text-sm font-semibold text-[#111827] truncate">{documentName}</h2>
            <p className="text-xs text-[#64748B]">Referenced page: {pageNumber}</p>
          </div>
          <div className="flex items-center gap-2">
            {url ? (
              <a
                href={url}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1 rounded-md border border-[#E5E7EB] px-2.5 py-1 text-xs font-medium text-[#111827] hover:bg-[#F8FAFC]"
              >
                <ExternalLink className="h-3.5 w-3.5" />
                Open tab
              </a>
            ) : null}
            <button
              type="button"
              onClick={onClose}
              aria-label="Close PDF viewer"
              className="rounded-md p-1.5 text-[#64748B] hover:bg-[#F8FAFC] hover:text-[#111827]"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
        </div>
        <div className="flex-1 bg-[#F8FAFC] flex items-center justify-center">
          {error ? (
            <p className="text-sm text-red-600">{error}</p>
          ) : url ? (
            <iframe src={url} title={documentName} className="h-full w-full border-0" />
          ) : (
            <p className="text-sm text-[#64748B]">Loading protected PDF...</p>
          )}
        </div>
      </div>
    </div>
  );
}
