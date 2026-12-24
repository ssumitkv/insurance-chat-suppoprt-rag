"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { apiFetch } from "@/lib/api-client";
import type {
  AnalyticsOverview,
  ChunkListResponse,
  DashboardStats,
  DocumentDetail,
  DocumentItem,
  DocumentListResponse,
} from "@/lib/types";

export function useDocuments(params: {
  search?: string;
  category?: string;
  status?: string;
  page?: number;
  pageSize?: number;
}) {
  const sp = new URLSearchParams();
  if (params.search) sp.set("search", params.search);
  if (params.category) sp.set("category", params.category);
  if (params.status) sp.set("status", params.status);
  sp.set("page", String(params.page ?? 1));
  sp.set("page_size", String(params.pageSize ?? 20));

  return useQuery({
    queryKey: ["admin-documents", sp.toString()],
    queryFn: () => apiFetch<DocumentListResponse>(`/admin/documents?${sp.toString()}`),
    refetchInterval: (query) => {
      const hasProcessing = query.state.data?.items.some((d) =>
        ["UPLOADED", "EXTRACTING", "CHUNKING", "EMBEDDING", "INDEXING"].includes(d.status)
      );
      return hasProcessing ? 3000 : false;
    },
  });
}

export function useDocumentDetail(documentId: string) {
  return useQuery({
    queryKey: ["admin-document", documentId],
    queryFn: () => apiFetch<DocumentDetail>(`/admin/documents/${documentId}`),
    enabled: Boolean(documentId),
    refetchInterval: (query) => {
      const status = query.state.data?.status;
      if (!status) return false;
      return ["UPLOADED", "EXTRACTING", "CHUNKING", "EMBEDDING", "INDEXING"].includes(status)
        ? 3000
        : false;
    },
  });
}

export function useDocumentChunks(documentId: string, page = 1) {
  return useQuery({
    queryKey: ["admin-document-chunks", documentId, page],
    queryFn: () =>
      apiFetch<ChunkListResponse>(`/admin/documents/${documentId}/chunks?page=${page}&page_size=25`),
    enabled: Boolean(documentId),
  });
}

export function useDashboardStats() {
  return useQuery({
    queryKey: ["admin-dashboard-stats"],
    queryFn: () => apiFetch<DashboardStats>("/admin/dashboard/stats"),
  });
}

export function useAnalyticsOverview() {
  return useQuery({
    queryKey: ["admin-analytics-overview"],
    queryFn: () => apiFetch<AnalyticsOverview>("/admin/analytics/overview"),
  });
}

export function useDocumentMutations() {
  const qc = useQueryClient();
  const invalidate = () => {
    void qc.invalidateQueries({ queryKey: ["admin-documents"] });
    void qc.invalidateQueries({ queryKey: ["admin-dashboard-stats"] });
  };

  const publish = useMutation({
    mutationFn: (id: string) =>
      apiFetch<DocumentItem>(`/admin/documents/${id}/publish`, { method: "POST" }),
    onSuccess: invalidate,
  });

  const reprocess = useMutation({
    mutationFn: (id: string) =>
      apiFetch(`/admin/documents/${id}/reprocess`, { method: "POST" }),
    onSuccess: invalidate,
  });

  const toggleActive = useMutation({
    mutationFn: ({ id, is_active }: { id: string; is_active: boolean }) =>
      apiFetch<DocumentItem>(`/admin/documents/${id}`, {
        method: "PATCH",
        body: JSON.stringify({ is_active }),
      }),
    onSuccess: invalidate,
  });

  const archive = useMutation({
    mutationFn: (id: string) =>
      apiFetch<void>(`/admin/documents/${id}`, { method: "DELETE" }),
    onSuccess: invalidate,
  });

  return { publish, reprocess, toggleActive, archive };
}
