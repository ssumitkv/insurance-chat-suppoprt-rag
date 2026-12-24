"use client";

import { Play } from "lucide-react";
import { useState } from "react";

import { MarkdownRenderer } from "@/components/chat/markdown-renderer";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { useDocuments } from "@/hooks/use-documents";
import { apiFetch } from "@/lib/api-client";
import type { PlaygroundChatResponse } from "@/lib/types";

export default function RagPlaygroundPage() {
  const { data: docsData } = useDocuments({ status: "READY", pageSize: 50 });
  const [question, setQuestion] = useState("");
  const [documentId, setDocumentId] = useState("");
  const [topK, setTopK] = useState(8);
  const [finalK, setFinalK] = useState(5);
  const [minScore, setMinScore] = useState(0.65);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<PlaygroundChatResponse | null>(null);

  const runTest = async (mode: "retrieve" | "chat") => {
    if (!question.trim()) return;
    setLoading(true);
    setError(null);
    try {
      const res = await apiFetch<PlaygroundChatResponse>(`/admin/playground/${mode}`, {
        method: "POST",
        body: JSON.stringify({
          question: question.trim(),
          document_id: documentId || null,
          top_k: topK,
          final_k: finalK,
          min_score: minScore,
        }),
      });
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Playground request failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6 max-w-6xl">
      <div>
        <h1 className="text-xl font-semibold text-[#111827]">RAG Playground</h1>
        <p className="text-sm text-[#64748B]">
          Debug retrieval scores, chunk metadata, context construction, and grounded generation.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-5 space-y-4 rounded-xl border border-[#E5E7EB] bg-white p-5 h-fit">
          <div>
            <label className="block text-xs font-medium text-[#334155] mb-1">Test Question</label>
            <textarea
              rows={4}
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="e.g. What is the maternity waiting period?"
              className="w-full rounded-lg border border-[#E5E7EB] p-3 text-sm focus:border-[#2563EB] focus:outline-none"
            />
          </div>

          <div>
            <label className="block text-xs font-medium text-[#334155] mb-1">
              Policy Document (Optional)
            </label>
            <select
              value={documentId}
              onChange={(e) => setDocumentId(e.target.value)}
              className="w-full rounded-lg border border-[#E5E7EB] px-3 py-2 text-sm bg-white"
            >
              <option value="">All published documents</option>
              {(docsData?.items ?? []).map((d) => (
                <option key={d.id} value={d.id}>
                  {d.name} (v{d.version})
                </option>
              ))}
            </select>
          </div>

          <div className="grid grid-cols-3 gap-3">
            <div>
              <label className="block text-xs font-medium text-[#334155] mb-1">Top K</label>
              <input
                type="number"
                min={1}
                max={20}
                value={topK}
                onChange={(e) => setTopK(Number(e.target.value))}
                className="w-full rounded-lg border border-[#E5E7EB] px-2.5 py-1.5 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-[#334155] mb-1">Final K</label>
              <input
                type="number"
                min={1}
                max={10}
                value={finalK}
                onChange={(e) => setFinalK(Number(e.target.value))}
                className="w-full rounded-lg border border-[#E5E7EB] px-2.5 py-1.5 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-[#334155] mb-1">Min Score</label>
              <input
                type="number"
                min={0}
                max={1}
                step={0.05}
                value={minScore}
                onChange={(e) => setMinScore(Number(e.target.value))}
                className="w-full rounded-lg border border-[#E5E7EB] px-2.5 py-1.5 text-sm"
              />
            </div>
          </div>

          <div className="flex gap-2 pt-2">
            <Button
              variant="outline"
              disabled={loading || !question.trim()}
              onClick={() => void runTest("retrieve")}
              className="flex-1"
            >
              Retrieve Only
            </Button>
            <Button
              disabled={loading || !question.trim()}
              onClick={() => void runTest("chat")}
              className="flex-1"
            >
              <Play className="h-3.5 w-3.5" />
              {loading ? "Running..." : "Run RAG"}
            </Button>
          </div>

          {error ? (
            <p className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-xs text-red-700">
              {error}
            </p>
          ) : null}
        </div>

        <div className="lg:col-span-7 space-y-4">
          {!result ? (
            <div className="rounded-xl border border-[#E5E7EB] bg-white p-10 text-center text-sm text-[#64748B]">
              Run a test query to inspect retrieval latency, similarity scores, page numbers, and generated answer.
            </div>
          ) : (
            <>
              <div className="flex flex-wrap gap-2">
                <Badge tone="blue">Retrieval: {result.retrieval_latency_ms} ms</Badge>
                {typeof result.generation_latency_ms === "number" ? (
                  <Badge tone="blue">Generation: {result.generation_latency_ms} ms</Badge>
                ) : null}
                <Badge tone={result.sufficient_context ? "green" : "amber"}>
                  {result.sufficient_context ? "Sufficient Context" : "Insufficient Context"}
                </Badge>
              </div>

              {result.answer ? (
                <section className="rounded-xl border border-[#E5E7EB] bg-white p-5">
                  <h2 className="text-xs font-semibold uppercase tracking-wide text-[#64748B] mb-2">
                    Generated Answer
                  </h2>
                  <MarkdownRenderer content={result.answer} />
                </section>
              ) : null}

              <section className="rounded-xl border border-[#E5E7EB] bg-white p-5">
                <h2 className="text-xs font-semibold uppercase tracking-wide text-[#64748B] mb-3">
                  Retrieved Chunks ({result.chunks.length})
                </h2>
                <div className="space-y-3">
                  {result.chunks.map((c) => (
                    <div key={c.chunk_id} className="rounded-lg border border-[#E5E7EB] bg-[#F8FAFC] p-3">
                      <div className="flex flex-wrap items-center gap-2 mb-1.5">
                        <Badge tone="neutral">{c.document_name}</Badge>
                        <Badge tone="neutral">Page {c.page_number}</Badge>
                        <Badge tone="blue">Score {c.relevance_score.toFixed(4)}</Badge>
                        {c.section_title ? (
                          <span className="text-[11px] text-[#64748B]">{c.section_title}</span>
                        ) : null}
                      </div>
                      <p className="text-xs text-[#111827] whitespace-pre-wrap">{c.content}</p>
                    </div>
                  ))}
                </div>
              </section>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
