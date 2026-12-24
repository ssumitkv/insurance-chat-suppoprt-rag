"use client";

import { StatsCard } from "@/components/admin/stats-card";
import { useAnalyticsOverview } from "@/hooks/use-documents";

export default function AdminAnalyticsPage() {
  const { data, isLoading } = useAnalyticsOverview();

  if (isLoading || !data) {
    return <p className="text-sm text-[#64748B]">Loading analytics...</p>;
  }

  return (
    <div className="space-y-6 max-w-5xl">
      <div>
        <h1 className="text-xl font-semibold text-[#111827]">Analytics</h1>
        <p className="text-sm text-[#64748B]">Operational metrics and feedback overview.</p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        <StatsCard label="Total Messages" value={data.total_messages} />
        <StatsCard label="Positive Feedback (Up)" value={data.total_feedback_up} />
        <StatsCard label="Negative Feedback (Down)" value={data.total_feedback_down} />
        <StatsCard
          label="Avg Retrieval Latency"
          value={
            data.avg_retrieval_latency_ms !== null ? `${data.avg_retrieval_latency_ms} ms` : "—"
          }
        />
        <StatsCard
          label="Avg Generation Latency"
          value={
            data.avg_generation_latency_ms !== null ? `${data.avg_generation_latency_ms} ms` : "—"
          }
        />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <section className="rounded-xl border border-[#E5E7EB] bg-white p-5">
          <h2 className="text-sm font-semibold text-[#111827] mb-3">Documents by Status</h2>
          <div className="space-y-2 text-sm">
            {Object.entries(data.status_breakdown).map(([k, v]) => (
              <div key={k} className="flex justify-between">
                <span className="text-[#475569]">{k}</span>
                <span className="font-medium text-[#111827]">{v}</span>
              </div>
            ))}
          </div>
        </section>

        <section className="rounded-xl border border-[#E5E7EB] bg-white p-5">
          <h2 className="text-sm font-semibold text-[#111827] mb-3">Documents by Category</h2>
          <div className="space-y-2 text-sm">
            {Object.entries(data.category_breakdown).map(([k, v]) => (
              <div key={k} className="flex justify-between">
                <span className="text-[#475569]">{k}</span>
                <span className="font-medium text-[#111827]">{v}</span>
              </div>
            ))}
          </div>
        </section>
      </div>
    </div>
  );
}
