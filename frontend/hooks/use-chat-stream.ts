"use client";

import { useCallback, useRef, useState } from "react";

import { API_BASE_URL, getAccessToken } from "@/lib/api-client";
import { SSEParser } from "@/lib/sse-parser";
import type { ChatMessage, MessageSource, StreamStage } from "@/lib/types";

interface UseChatStreamOptions {
  conversationId: string;
  onComplete?: () => void;
}

export function useChatStream({ conversationId, onComplete }: UseChatStreamOptions) {
  const [isStreaming, setIsStreaming] = useState(false);
  const [stage, setStage] = useState<StreamStage | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [streamingContent, setStreamingContent] = useState("");
  const [streamingSources, setStreamingSources] = useState<MessageSource[]>([]);
  const abortRef = useRef<AbortController | null>(null);

  const stop = useCallback(() => {
    abortRef.current?.abort();
    abortRef.current = null;
    setIsStreaming(false);
    setStage(null);
  }, []);

  const sendMessage = useCallback(
    async (
      message: string,
      options?: {
        documentId?: string | null;
        onOptimisticUser?: (msg: ChatMessage) => void;
        onStreamDone?: (finalMessage: ChatMessage) => void;
      }
    ) => {
      if (isStreaming || !message.trim()) return;
      setError(null);
      setIsStreaming(true);
      setStage("REWRITING_QUERY");
      setStreamingContent("");
      setStreamingSources([]);

      const controller = new AbortController();
      abortRef.current = controller;

      options?.onOptimisticUser?.({
        id: `temp-user-${Date.now()}`,
        conversation_id: conversationId,
        role: "USER",
        content: message.trim(),
        status: "COMPLETED",
        sources: [],
        created_at: new Date().toISOString(),
      });

      const parser = new SSEParser();
      let accumulated = "";
      let verifiedSources: MessageSource[] = [];
      let finalMessageId = `assistant-${Date.now()}`;

      try {
        const token = getAccessToken();
        const res = await fetch(`${API_BASE_URL}/conversations/${conversationId}/messages`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Accept: "text/event-stream",
            ...(token ? { Authorization: `Bearer ${token}` } : {}),
          },
          body: JSON.stringify({
            message: message.trim(),
            document_id: options?.documentId ?? null,
          }),
          signal: controller.signal,
        });

        if (!res.ok || !res.body) {
          throw new Error(`Unable to send message (${res.status})`);
        }

        const reader = res.body.getReader();
        const decoder = new TextDecoder();

        const handleEvents = (events: ReturnType<SSEParser["push"]>) => {
          for (const evt of events) {
            let parsed: Record<string, unknown> = {};
            try {
              parsed = JSON.parse(evt.data) as Record<string, unknown>;
            } catch {
              continue;
            }
            if (evt.event === "status" && typeof parsed.stage === "string") {
              setStage(parsed.stage as StreamStage);
            } else if (evt.event === "token" && typeof parsed.text === "string") {
              accumulated += parsed.text;
              setStreamingContent(accumulated);
            } else if (evt.event === "sources" && Array.isArray(parsed.sources)) {
              verifiedSources = parsed.sources as MessageSource[];
              setStreamingSources(verifiedSources);
            } else if (evt.event === "done" && typeof parsed.message_id === "string") {
              finalMessageId = parsed.message_id;
            } else if (evt.event === "error") {
              setError(
                typeof parsed.message === "string"
                  ? parsed.message
                  : "Unable to generate response"
              );
            }
          }
        };

        while (true) {
          const { value, done } = await reader.read();
          if (done) break;
          handleEvents(parser.push(decoder.decode(value, { stream: true })));
        }
        handleEvents(parser.flush());

        if (accumulated) {
          options?.onStreamDone?.({
            id: finalMessageId,
            conversation_id: conversationId,
            role: "ASSISTANT",
            content: accumulated,
            status: "COMPLETED",
            sources: verifiedSources,
            created_at: new Date().toISOString(),
          });
        }
        onComplete?.();
      } catch (err) {
        if ((err as Error).name === "AbortError") {
          if (accumulated) {
            options?.onStreamDone?.({
              id: finalMessageId,
              conversation_id: conversationId,
              role: "ASSISTANT",
              content: accumulated,
              status: "INTERRUPTED",
              sources: verifiedSources,
              created_at: new Date().toISOString(),
            });
          }
        } else {
          setError(err instanceof Error ? err.message : "Streaming connection failed");
        }
      } finally {
        abortRef.current = null;
        setIsStreaming(false);
        setStage(null);
        setStreamingContent("");
      }
    },
    [conversationId, isStreaming, onComplete]
  );

  return {
    isStreaming,
    stage,
    error,
    setError,
    streamingContent,
    streamingSources,
    sendMessage,
    stop,
  };
}
