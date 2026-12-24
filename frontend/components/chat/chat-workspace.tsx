"use client";

import { AlertCircle, Menu, ShieldCheck } from "lucide-react";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useRef, useState } from "react";

import { PdfViewerModal } from "@/components/admin/pdf-viewer";
import { AssistantMessage } from "@/components/chat/assistant-message";
import { ChatInput } from "@/components/chat/chat-input";
import { ChatSidebar } from "@/components/chat/chat-sidebar";
import { SuggestedQuestions } from "@/components/chat/suggested-questions";
import { UserMessage } from "@/components/chat/user-message";
import { useAuth } from "@/components/providers";
import { useChatStream } from "@/hooks/use-chat-stream";
import {
  useConversationMessages,
  useConversations,
  useCreateConversation,
  useDeleteConversation,
} from "@/hooks/use-conversations";
import { apiFetch } from "@/lib/api-client";
import type { ChatMessage, FeedbackRating, MessageSource } from "@/lib/types";

export function ChatWorkspace({ conversationId }: { conversationId?: string }) {
  const { user, loading: authLoading, logout } = useAuth();
  const router = useRouter();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [input, setInput] = useState("");
  const [localMessages, setLocalMessages] = useState<ChatMessage[]>([]);
  const [activeSource, setActiveSource] = useState<MessageSource | null>(null);
  const [activeConvId, setActiveConvId] = useState<string | null>(conversationId ?? null);
  const bottomRef = useRef<HTMLDivElement>(null);
  const scrollContainerRef = useRef<HTMLDivElement>(null);
  const shouldAutoScrollRef = useRef(true);

  const { data: conversations = [], refetch: refetchConvs } = useConversations(Boolean(user));
  const { data: fetchedMessages } = useConversationMessages(activeConvId);
  const createConv = useCreateConversation();
  const deleteConv = useDeleteConversation();

  useEffect(() => {
    if (!authLoading && !user) {
      router.replace("/login");
    }
  }, [authLoading, user, router]);

  useEffect(() => {
    setActiveConvId(conversationId ?? null);
  }, [conversationId]);

  useEffect(() => {
    if (fetchedMessages) {
      setLocalMessages(fetchedMessages);
    } else if (!activeConvId) {
      setLocalMessages([]);
    }
  }, [fetchedMessages, activeConvId]);

  const {
    isStreaming,
    stage,
    error,
    setError,
    streamingContent,
    streamingSources,
    sendMessage,
    stop,
  } = useChatStream({
    conversationId: activeConvId ?? "pending",
    onComplete: () => {
      void refetchConvs();
    },
  });

  useEffect(() => {
    if (shouldAutoScrollRef.current) {
      bottomRef.current?.scrollIntoView({ behavior: "smooth" });
    }
  }, [localMessages, streamingContent, isStreaming]);

  const handleScroll = () => {
    const el = scrollContainerRef.current;
    if (!el) return;
    const distanceFromBottom = el.scrollHeight - el.scrollTop - el.clientHeight;
    shouldAutoScrollRef.current = distanceFromBottom < 120;
  };

  const handleNewChat = useCallback(async () => {
    const conv = await createConv.mutateAsync({});
    setSidebarOpen(false);
    router.push(`/chat/${conv.id}`);
  }, [createConv, router]);

  const handleDelete = async (id: string) => {
    await deleteConv.mutateAsync(id);
    if (activeConvId === id) {
      router.push("/chat");
    }
  };

  const submitText = async (text: string) => {
    const trimmed = text.trim();
    if (!trimmed || isStreaming) return;
    setInput("");
    setError(null);
    shouldAutoScrollRef.current = true;

    let targetId = activeConvId;
    if (!targetId) {
      const conv = await createConv.mutateAsync({});
      targetId = conv.id;
      setActiveConvId(targetId);
      window.history.replaceState(null, "", `/chat/${targetId}`);
    }

    await sendMessage(trimmed, {
      onOptimisticUser: (msg) => {
        setLocalMessages((prev) => [...prev, { ...msg, conversation_id: targetId! }]);
      },
      onStreamDone: (assistantMsg) => {
        setLocalMessages((prev) => [...prev, { ...assistantMsg, conversation_id: targetId! }]);
      },
    });
  };

  const handleFeedback = async (messageId: string, rating: FeedbackRating) => {
    setLocalMessages((prev) =>
      prev.map((m) => (m.id === messageId ? { ...m, feedback_rating: rating } : m))
    );
    try {
      await apiFetch(`/messages/${messageId}/feedback`, {
        method: "POST",
        body: JSON.stringify({ rating }),
      });
    } catch {
      // Keep UI responsive; server error silently reverts on refresh
    }
  };

  const handleRegenerate = () => {
    const lastUser = [...localMessages].reverse().find((m) => m.role === "USER");
    if (lastUser) {
      void submitText(lastUser.content);
    }
  };

  if (authLoading || !user) {
    return (
      <div className="flex h-screen items-center justify-center bg-white text-sm text-[#64748B]">
        Loading InsureAI...
      </div>
    );
  }

  return (
    <div className="flex h-screen w-full overflow-hidden bg-white">
      <ChatSidebar
        conversations={conversations}
        activeId={activeConvId}
        user={user}
        openMobile={sidebarOpen}
        onCloseMobile={() => setSidebarOpen(false)}
        onNewChat={handleNewChat}
        onDelete={handleDelete}
        onLogout={logout}
      />

      <div className="flex flex-1 flex-col min-w-0">
        <header className="flex h-14 shrink-0 items-center justify-between border-b border-[#E5E7EB] bg-white px-4">
          <div className="flex items-center gap-2.5">
            <button
              type="button"
              onClick={() => setSidebarOpen(true)}
              aria-label="Open menu"
              className="md:hidden rounded-md p-1.5 text-[#64748B] hover:bg-[#F8FAFC]"
            >
              <Menu className="h-5 w-5" />
            </button>
            <h1 className="text-sm font-semibold text-[#111827]">Insurance Assistant</h1>
          </div>
          <span className="inline-flex items-center gap-1.5 text-xs text-emerald-700">
            <span className="h-2 w-2 rounded-full bg-emerald-500" />
            Online
          </span>
        </header>

        <main
          ref={scrollContainerRef}
          onScroll={handleScroll}
          className="flex-1 overflow-y-auto px-4 py-6"
        >
          {localMessages.length === 0 && !isStreaming ? (
            <div className="flex h-full flex-col items-center justify-center text-center px-4">
              <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-2xl border border-[#E5E7EB] bg-[#F8FAFC] text-[#2563EB] shadow-sm">
                <ShieldCheck className="h-6 w-6" />
              </div>
              <h2 className="text-2xl font-semibold tracking-tight text-[#111827]">
                How can I help you today?
              </h2>
              <p className="mt-2 max-w-md text-sm text-[#64748B]">
                Ask about policy coverage, exclusions, waiting periods, or claims.
              </p>
              <SuggestedQuestions onSelect={(q) => void submitText(q)} />
            </div>
          ) : (
            <div className="space-y-6 pb-4">
              {localMessages.map((msg, idx) =>
                msg.role === "USER" ? (
                  <UserMessage key={msg.id} message={msg} />
                ) : (
                  <AssistantMessage
                    key={msg.id}
                    message={msg}
                    showRegenerate={idx === localMessages.length - 1 && !isStreaming}
                    onRegenerate={handleRegenerate}
                    onFeedback={handleFeedback}
                    onSelectSource={setActiveSource}
                  />
                )
              )}

              {isStreaming ? (
                <AssistantMessage
                  message={{
                    id: "temp-streaming",
                    conversation_id: activeConvId ?? "pending",
                    role: "ASSISTANT",
                    content: streamingContent,
                    status: "STREAMING",
                    sources: streamingSources,
                    created_at: new Date().toISOString(),
                  }}
                  isStreaming
                  streamStage={stage}
                  onSelectSource={setActiveSource}
                />
              ) : null}

              {error ? (
                <div className="max-w-3xl mx-auto flex items-center gap-2 rounded-lg border border-red-200 bg-red-50 px-3.5 py-2.5 text-sm text-red-700">
                  <AlertCircle className="h-4 w-4 shrink-0" />
                  <span className="flex-1">{error}</span>
                  <button
                    type="button"
                    onClick={handleRegenerate}
                    className="text-xs font-medium underline"
                  >
                    Retry
                  </button>
                </div>
              ) : null}

              <div ref={bottomRef} />
            </div>
          )}
        </main>

        <footer className="shrink-0 bg-white px-4 pb-4 pt-2 border-t border-[#F1F5F9]">
          <ChatInput
            value={input}
            onChange={setInput}
            onSend={() => void submitText(input)}
            onStop={stop}
            isStreaming={isStreaming}
          />
        </footer>
      </div>

      {activeSource ? (
        <PdfViewerModal
          documentId={activeSource.document_id}
          documentName={activeSource.document_name}
          pageNumber={activeSource.page_number}
          admin={user.role === "ADMIN"}
          onClose={() => setActiveSource(null)}
        />
      ) : null}
    </div>
  );
}
