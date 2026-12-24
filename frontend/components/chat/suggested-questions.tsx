"use client";

import { MessageSquareText } from "lucide-react";

const SUGGESTED_QUESTIONS = [
  "What is the maternity waiting period?",
  "How do I file a reimbursement claim?",
  "What is excluded from my policy?",
  "Are pre-existing diseases covered?",
];

export function SuggestedQuestions({ onSelect }: { onSelect: (q: string) => void }) {
  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5 w-full max-w-2xl mt-6">
      {SUGGESTED_QUESTIONS.map((q) => (
        <button
          key={q}
          type="button"
          onClick={() => onSelect(q)}
          className="flex items-start gap-2.5 rounded-xl border border-[#E5E7EB] bg-white p-3.5 text-left text-sm text-[#111827] hover:bg-[#F8FAFC] hover:border-[#CBD5E1] transition-colors shadow-sm"
        >
          <MessageSquareText className="h-4 w-4 text-[#2563EB] mt-0.5 shrink-0" />
          <span>{q}</span>
        </button>
      ))}
    </div>
  );
}
