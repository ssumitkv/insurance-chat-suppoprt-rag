"use client";

import { Check, Copy, RefreshCw, ShieldCheck, ThumbsDown, ThumbsUp } from "lucide-react";
import { useState } from "react";

import { MarkdownRenderer } from "@/components/chat/markdown-renderer";
import { SourceCitations } from "@/components/chat/source-citations";
import { StreamingIndicator } from "@/components/chat/streaming-indicator";
import type { ChatMessage, FeedbackRating, MessageSource, StreamStage } from "@/lib/types";
import { cn } from "@/lib/utils";

export function AssistantMessage({
  message,
  isStreaming = false,
  streamStage = null,
  showRegenerate = false,
  onRegenerate,
  onFeedback,
  onSelectSource,
}: {
  message: ChatMessage;
  isStreaming?: boolean;
  streamStage?: StreamStage | null;
  showRegenerate?: boolean;
  onRegenerate?: () => void;
  onFeedback?: (messageId: string, rating: FeedbackRating) => void;
  onSelectSource: (source: MessageSource) => void;
}) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    await navigator.clipboard.writeText(message.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  };

  return (
    <div className="flex items-start gap-3 max-w-3xl mx-auto w-full">
      <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full border border-[#E5E7EB] bg-[#F8FAFC] text-[#2563EB]">
        <ShieldCheck className="h-4 w-4" />
      </div>
      <div className="flex-1 min-w-0">
        {isStreaming && !message.content ? (
          <StreamingIndicator stage={streamStage} />
        ) : (
          <MarkdownRenderer content={message.content} />
        )}

        {message.status === "INTERRUPTED" ? (
          <p className="mt-1 text-xs text-amber-600">Response stopped.</p>
        ) : null}

        {!isStreaming && message.sources.length > 0 ? (
          <SourceCitations sources={message.sources} onSelectSource={onSelectSource} />
        ) : null}

        {!isStreaming && message.content ? (
          <div className="mt-2 flex items-center gap-1">
            <button
              type="button"
              onClick={handleCopy}
              aria-label="Copy response"
              className="rounded-md p-1.5 text-[#64748B] hover:bg-[#F8FAFC] hover:text-[#111827] transition-colors"
            >
              {copied ? <Check className="h-3.5 w-3.5 text-emerald-600" /> : <Copy className="h-3.5 w-3.5" />}
            </button>
            {onFeedback && !message.id.startsWith("temp-") ? (
              <>
                <button
                  type="button"
                  onClick={() => onFeedback(message.id, "UP")}
                  aria-label="Thumbs up"
                  className={cn(
                    "rounded-md p-1.5 transition-colors hover:bg-[#F8FAFC]",
                    message.feedback_rating === "UP" ? "text-[#2563EB]" : "text-[#64748B]"
                  )}
                >
                  <ThumbsUp className="h-3.5 w-3.5" />
                </button>
                <button
                  type="button"
                  onClick={() => onFeedback(message.id, "DOWN")}
                  aria-label="Thumbs down"
                  className={cn(
                    "rounded-md p-1.5 transition-colors hover:bg-[#F8FAFC]",
                    message.feedback_rating === "DOWN" ? "text-red-600" : "text-[#64748B]"
                  )}
                >
                  <ThumbsDown className="h-3.5 w-3.5" />
                </button>
              </>
            ) : null}
            {showRegenerate && onRegenerate ? (
              <button
                type="button"
                onClick={onRegenerate}
                aria-label="Regenerate response"
                className="rounded-md p-1.5 text-[#64748B] hover:bg-[#F8FAFC] hover:text-[#111827] transition-colors"
              >
                <RefreshCw className="h-3.5 w-3.5" />
              </button>
            ) : null}
          </div>
        ) : null}
      </div>
    </div>
  );
}
