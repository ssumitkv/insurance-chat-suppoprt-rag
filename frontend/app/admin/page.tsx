"use client";

import Link from "next/link";

import { ProcessingStatus } from "@/components/admin/processing-status";
import { StatsCard } from "@/components/admin/stats-card";
import { Badge } from "@/components/ui/badge";
import { useDashboardStats } from "@/hooks/use-documents";
import { formatDate } from "@/lib/utils";

export default function AdminDashboardPage() {
  const { data, isLoading, error } = useDashboardStats();

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="h-7 w-48 rounded bg-slate-200 animate-pulse" />
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {Array.from({ length: 6 }).map((_, i) => (
            <div key={i} className="h-24 rounded-xl bg-slate-200 animate-pulse" />
          ))}
        </div>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
        Unable to load dashboard stats.
      </div>
    );
  }

  return (
    <div className="space-y-6 max-w-6xl">
      <div>
        <h1 className="text-xl font-semibold text-[#111827]">Dashboard</h1>
        <p className="text-sm text-[#64748B]">Overview of your InsureAI knowledge base and usage.</p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        <StatsCard label="Total Documents" value={data.total_documents} />
        <StatsCard
          label="Ready for Retrieval"
          value={data.ready_documents}
          sublabel={`${data.published_documents} published`}
        />
        <StatsCard label="Processing Documents" value={data.processing_documents} />
        <StatsCard label="Failed Documents" value={data.failed_documents} />
        <StatsCard label="Total Indexed Chunks" value={data.total_chunks} />
        <StatsCard label="Total Conversations" value={data.total_conversations} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <section className="rounded-xl border border-[#E5E7EB] bg-white p-5">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-sm font-semibold text-[#111827]">Recent Uploads</h2>
            <Link href="/admin/documents" className="text-xs font-medium text-[#2563EB] hover:underline">
              View all
            </Link>
          </div>
          {data.recent_documents.length === 0 ? (
            <p className="text-sm text-[#64748B] py-4">No documents uploaded yet.</p>
          ) : (
            <div className="divide-y divide-[#F1F5F9]">
              {data.recent_documents.map((doc) => (
                <div key={doc.id} className="flex items-center justify-between py-2.5 gap-3">
                  <div className="min-w-0">
                    <Link
                      href={`/admin/documents/${doc.id}`}
                      className="text-sm font-medium text-[#111827] hover:text-[#2563EB] truncate block"
                    >
                      {doc.name}
                    </Link>
                    <p className="text-xs text-[#64748B]">
                      {doc.category} · v{doc.version} · {formatDate(doc.created_at)}
                    </p>
                  </div>
                  <div className="flex items-center gap-2 shrink-0">
                    <ProcessingStatus status={doc.status} />
                    {doc.is_published ? <Badge tone="blue">Published</Badge> : null}
                  </div>
                </div>
              ))}
            </div>
          )}
        </section>

        <section className="rounded-xl border border-[#E5E7EB] bg-white p-5">
          <h2 className="text-sm font-semibold text-[#111827] mb-4">Recent Conversations</h2>
          {data.recent_conversations.length === 0 ? (
            <p className="text-sm text-[#64748B] py-4">No customer conversations yet.</p>
          ) : (
            <div className="divide-y divide-[#F1F5F9]">
              {data.recent_conversations.map((conv) => (
                <div key={conv.id} className="py-2.5 flex items-center justify-between gap-3">
                  <p className="text-sm text-[#111827] truncate">{conv.title}</p>
                  <span className="text-xs text-[#64748B] shrink-0">
                    {formatDate(conv.updated_at)}
                  </span>
                </div>
              ))}
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
