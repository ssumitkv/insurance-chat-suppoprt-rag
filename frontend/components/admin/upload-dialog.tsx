"use client";

import { UploadCloud, X } from "lucide-react";
import { useState } from "react";

import { Button } from "@/components/ui/button";
import { API_BASE_URL, getAccessToken } from "@/lib/api-client";
import type { DocumentCategory, DocumentType } from "@/lib/types";
import { uploadDocumentSchema, validatePdfFile } from "@/lib/validation";

const CATEGORIES: DocumentCategory[] = ["HEALTH", "MOTOR", "LIFE", "TRAVEL", "GENERAL"];
const TYPES: DocumentType[] = [
  "POLICY",
  "FAQ",
  "CLAIM_GUIDE",
  "EXCLUSIONS",
  "TERMS_AND_CONDITIONS",
  "GENERAL_KNOWLEDGE",
];

export function UploadDialog({
  open,
  onClose,
  onUploaded,
}: {
  open: boolean;
  onClose: () => void;
  onUploaded: () => void;
}) {
  const [file, setFile] = useState<File | null>(null);
  const [name, setName] = useState("");
  const [category, setCategory] = useState<DocumentCategory>("HEALTH");
  const [documentType, setDocumentType] = useState<DocumentType>("POLICY");
  const [version, setVersion] = useState("2026.1");
  const [effectiveFrom, setEffectiveFrom] = useState("");
  const [effectiveTo, setEffectiveTo] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [uploading, setUploading] = useState(false);

  if (!open) return null;

  const handleFilePick = (picked: File | null) => {
    const err = validatePdfFile(picked);
    if (err) {
      setError(err);
      setFile(null);
      return;
    }
    setError(null);
    setFile(picked);
    if (!name && picked) {
      setName(picked.name.replace(/\.pdf$/i, "").replace(/[-_]+/g, " "));
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const fileErr = validatePdfFile(file);
    if (fileErr || !file) {
      setError(fileErr ?? "Please select a PDF file");
      return;
    }
    const parsed = uploadDocumentSchema.safeParse({
      name,
      category,
      document_type: documentType,
      version,
      effective_from: effectiveFrom || undefined,
      effective_to: effectiveTo || undefined,
    });
    if (!parsed.success) {
      setError(parsed.error.issues[0]?.message ?? "Invalid document metadata");
      return;
    }

    setUploading(true);
    setError(null);
    try {
      const form = new FormData();
      form.append("file", file);
      form.append("name", parsed.data.name);
      form.append("category", parsed.data.category);
      form.append("document_type", parsed.data.document_type);
      form.append("version", parsed.data.version);
      if (parsed.data.effective_from) form.append("effective_from", parsed.data.effective_from);
      if (parsed.data.effective_to) form.append("effective_to", parsed.data.effective_to);

      const token = getAccessToken();
      const res = await fetch(`${API_BASE_URL}/admin/documents`, {
        method: "POST",
        headers: token ? { Authorization: `Bearer ${token}` } : undefined,
        body: form,
      });
      if (!res.ok) {
        const body = (await res.json().catch(() => ({}))) as { error?: { message?: string } };
        throw new Error(body.error?.message ?? `Upload failed (${res.status})`);
      }
      onUploaded();
      onClose();
      setFile(null);
      setName("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
      <div className="w-full max-w-lg rounded-xl border border-[#E5E7EB] bg-white shadow-xl">
        <div className="flex items-center justify-between border-b border-[#E5E7EB] px-5 py-4">
          <h2 className="text-base font-semibold text-[#111827]">Upload Policy Document</h2>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close upload dialog"
            className="text-[#64748B] hover:text-[#111827]"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
        <form onSubmit={handleSubmit} className="space-y-4 p-5">
          <label
            onDragOver={(e) => e.preventDefault()}
            onDrop={(e) => {
              e.preventDefault();
              handleFilePick(e.dataTransfer.files?.[0] ?? null);
            }}
            className="flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed border-[#CBD5E1] bg-[#F8FAFC] p-6 text-center hover:border-[#2563EB] transition-colors"
          >
            <UploadCloud className="h-8 w-8 text-[#2563EB] mb-2" />
            <p className="text-sm font-medium text-[#111827]">
              {file ? file.name : "Drag & drop a PDF here, or click to browse"}
            </p>
            <p className="mt-1 text-xs text-[#64748B]">PDF only, up to 25 MB</p>
            <input
              type="file"
              accept="application/pdf,.pdf"
              className="hidden"
              onChange={(e) => handleFilePick(e.target.files?.[0] ?? null)}
            />
          </label>

          <div>
            <label className="block text-xs font-medium text-[#334155] mb-1">Document Name</label>
            <input
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              required
              placeholder="e.g. Health Secure Gold Policy"
              className="w-full rounded-lg border border-[#E5E7EB] px-3 py-2 text-sm focus:border-[#2563EB] focus:outline-none"
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-[#334155] mb-1">Category</label>
              <select
                value={category}
                onChange={(e) => setCategory(e.target.value as DocumentCategory)}
                className="w-full rounded-lg border border-[#E5E7EB] px-3 py-2 text-sm bg-white"
              >
                {CATEGORIES.map((c) => (
                  <option key={c} value={c}>
                    {c}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-[#334155] mb-1">Document Type</label>
              <select
                value={documentType}
                onChange={(e) => setDocumentType(e.target.value as DocumentType)}
                className="w-full rounded-lg border border-[#E5E7EB] px-3 py-2 text-sm bg-white"
              >
                {TYPES.map((t) => (
                  <option key={t} value={t}>
                    {t}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="grid grid-cols-3 gap-3">
            <div>
              <label className="block text-xs font-medium text-[#334155] mb-1">Version</label>
              <input
                type="text"
                value={version}
                onChange={(e) => setVersion(e.target.value)}
                required
                className="w-full rounded-lg border border-[#E5E7EB] px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-[#334155] mb-1">Effective From</label>
              <input
                type="date"
                value={effectiveFrom}
                onChange={(e) => setEffectiveFrom(e.target.value)}
                className="w-full rounded-lg border border-[#E5E7EB] px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-[#334155] mb-1">Effective To</label>
              <input
                type="date"
                value={effectiveTo}
                onChange={(e) => setEffectiveTo(e.target.value)}
                className="w-full rounded-lg border border-[#E5E7EB] px-3 py-2 text-sm"
              />
            </div>
          </div>

          {error ? (
            <p className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-xs text-red-700">
              {error}
            </p>
          ) : null}

          <div className="flex justify-end gap-2 pt-2">
            <Button variant="outline" onClick={onClose} disabled={uploading}>
              Cancel
            </Button>
            <Button type="submit" disabled={uploading}>
              {uploading ? "Uploading..." : "Upload & Queue"}
            </Button>
          </div>
        </form>
      </div>
    </div>
  );
}
