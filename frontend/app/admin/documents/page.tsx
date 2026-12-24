"use client";

import { Plus, RefreshCw, Search, Upload } from "lucide-react";
import Link from "next/link";
import { useState } from "react";

import { ProcessingStatus } from "@/components/admin/processing-status";
import { UploadDialog } from "@/components/admin/upload-dialog";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { useDocumentMutations, useDocuments } from "@/hooks/use-documents";
import { formatDate } from "@/lib/utils";

export default function AdminDocumentsPage() {
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("");
  const [status, setStatus] = useState("");
  const [page, setPage] = useState(1);
  const [uploadOpen, setUploadOpen] = useState(false);

  const { data, isLoading, refetch } = useDocuments({ search, category, status, page });
  const { publish, reprocess, archive } = useDocumentMutations();

  return (
    <div className="space-y-6 max-w-6xl">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold text-[#111827]">Documents</h1>
          <p className="text-sm text-[#64748B]">
            Manage policy PDFs, monitor ingestion status, and publish verified documents.
          </p>
        </div>
        <Button onClick={() => setUploadOpen(true)}>
          <Plus className="h-4 w-4" />
          Upload PDF
        </Button>
      </div>

      <div className="flex flex-wrap gap-3">
        <div className="relative flex-1 min-w-[220px]">
          <Search className="h-4 w-4 text-[#94A3B8] absolute left-3 top-2.5" />
          <input
            type="text"
            value={search}
            onChange={(e) => {
              setSearch(e.target.value);
              setPage(1);
            }}
            placeholder="Search documents..."
            className="w-full rounded-lg border border-[#E5E7EB] bg-white pl-9 pr-3 py-2 text-sm focus:border-[#2563EB] focus:outline-none"
          />
        </div>
        <select
          value={category}
          onChange={(e) => {
            setCategory(e.target.value);
            setPage(1);
          }}
          className="rounded-lg border border-[#E5E7EB] bg-white px-3 py-2 text-sm"
        >
          <option value="">All Categories</option>
          {["HEALTH", "MOTOR", "LIFE", "TRAVEL", "GENERAL"].map((c) => (
            <option key={c} value={c}>
              {c}
            </option>
          ))}
        </select>
        <select
          value={status}
          onChange={(e) => {
            setStatus(e.target.value);
            setPage(1);
          }}
          className="rounded-lg border border-[#E5E7EB] bg-white px-3 py-2 text-sm"
        >
          <option value="">All Statuses</option>
          {["UPLOADED", "EXTRACTING", "CHUNKING", "EMBEDDING", "INDEXING", "READY", "FAILED", "ARCHIVED"].map(
            (s) => (
              <option key={s} value={s}>
                {s}
              </option>
            )
          )}
        </select>
        <Button variant="outline" onClick={() => void refetch()}>
          <RefreshCw className="h-4 w-4" />
        </Button>
      </div>

      <div className="rounded-xl border border-[#E5E7EB] bg-white overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-[#E5E7EB] bg-[#F8FAFC] text-xs font-medium text-[#64748B]">
            <tr>
              <th className="px-4 py-3">Document</th>
              <th className="px-4 py-3">Category</th>
              <th className="px-4 py-3">Type</th>
              <th className="px-4 py-3">Version</th>
              <th className="px-4 py-3">Status</th>
              <th className="px-4 py-3">Chunks</th>
              <th className="px-4 py-3">Created</th>
              <th className="px-4 py-3 text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[#F1F5F9]">
            {isLoading ? (
              <tr>
                <td colSpan={8} className="px-4 py-8 text-center text-[#64748B]">
                  Loading documents...
                </td>
              </tr>
            ) : !data || data.items.length === 0 ? (
              <tr>
                <td colSpan={8} className="px-4 py-12 text-center">
                  <Upload className="h-8 w-8 text-[#CBD5E1] mx-auto mb-2" />
                  <p className="text-sm text-[#64748B]">No documents found. Upload your first policy PDF.</p>
                </td>
              </tr>
            ) : (
              data.items.map((doc) => (
                <tr key={doc.id} className="hover:bg-[#F8FAFC]">
                  <td className="px-4 py-3">
                    <Link
                      href={`/admin/documents/${doc.id}`}
                      className="font-medium text-[#111827] hover:text-[#2563EB]"
                    >
                      {doc.name}
                    </Link>
                    {doc.is_published ? (
                      <Badge tone="blue" className="ml-2">
                        Published
                      </Badge>
                    ) : null}
                  </td>
                  <td className="px-4 py-3 text-[#475569]">{doc.category}</td>
                  <td className="px-4 py-3 text-[#475569]">{doc.document_type}</td>
                  <td className="px-4 py-3 text-[#475569]">{doc.version}</td>
                  <td className="px-4 py-3">
                    <ProcessingStatus status={doc.status} />
                  </td>
                  <td className="px-4 py-3 text-[#475569]">{doc.chunk_count}</td>
                  <td className="px-4 py-3 text-[#64748B]">{formatDate(doc.created_at)}</td>
                  <td className="px-4 py-3 text-right space-x-2 whitespace-nowrap">
                    {doc.status === "READY" && !doc.is_published ? (
                      <Button
                        size="sm"
                        onClick={() => publish.mutate(doc.id)}
                        disabled={publish.isPending}
                      >
                        Publish
                      </Button>
                    ) : null}
                    {doc.status === "FAILED" ? (
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => reprocess.mutate(doc.id)}
                      >
                        Reprocess
                      </Button>
                    ) : null}
                    {doc.status !== "ARCHIVED" ? (
                      <Button
                        size="sm"
                        variant="ghost"
                        onClick={() => archive.mutate(doc.id)}
                      >
                        Archive
                      </Button>
                    ) : null}
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {data && data.total > data.page_size ? (
        <div className="flex items-center justify-end gap-2">
          <Button
            variant="outline"
            size="sm"
            disabled={page <= 1}
            onClick={() => setPage((p) => p - 1)}
          >
            Previous
          </Button>
          <span className="text-xs text-[#64748B]">Page {page}</span>
          <Button
            variant="outline"
            size="sm"
            disabled={page * data.page_size >= data.total}
            onClick={() => setPage((p) => p + 1)}
          >
            Next
          </Button>
        </div>
      ) : null}

      <UploadDialog
        open={uploadOpen}
        onClose={() => setUploadOpen(false)}
        onUploaded={() => void refetch()}
      />
    </div>
  );
}
