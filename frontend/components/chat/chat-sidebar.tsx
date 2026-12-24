"use client";

import { LayoutDashboard, LogOut, MessageSquare, Plus, ShieldCheck, Trash2, X } from "lucide-react";
import Link from "next/link";

import type { Conversation, User } from "@/lib/types";
import { cn } from "@/lib/utils";

export function ChatSidebar({
  conversations,
  activeId,
  user,
  openMobile,
  onCloseMobile,
  onNewChat,
  onDelete,
  onLogout,
}: {
  conversations: Conversation[];
  activeId: string | null;
  user: User | null;
  openMobile: boolean;
  onCloseMobile: () => void;
  onNewChat: () => void;
  onDelete: (id: string) => void;
  onLogout: () => void;
}) {
  return (
    <>
      {openMobile ? (
        <div
          className="fixed inset-0 z-30 bg-black/20 md:hidden"
          onClick={onCloseMobile}
          aria-hidden="true"
        />
      ) : null}
      <aside
        className={cn(
          "fixed inset-y-0 left-0 z-40 flex w-64 flex-col border-r border-[#E5E7EB] bg-[#F8FAFC] transition-transform md:static md:translate-x-0",
          openMobile ? "translate-x-0" : "-translate-x-full"
        )}
      >
        <div className="flex items-center justify-between px-4 h-14 border-b border-[#E5E7EB]">
          <Link href="/chat" className="flex items-center gap-2 font-semibold text-[#111827]">
            <ShieldCheck className="h-5 w-5 text-[#2563EB]" />
            <span>InsureAI</span>
          </Link>
          <button
            type="button"
            onClick={onCloseMobile}
            className="md:hidden p-1 text-[#64748B] hover:text-[#111827]"
            aria-label="Close sidebar"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <div className="p-3">
          <button
            type="button"
            onClick={onNewChat}
            className="flex w-full items-center justify-center gap-2 rounded-lg border border-[#E5E7EB] bg-white px-3 py-2 text-sm font-medium text-[#111827] hover:bg-[#F1F5F9] transition-colors shadow-sm"
          >
            <Plus className="h-4 w-4" />
            New Chat
          </button>
        </div>

        <div className="flex-1 overflow-y-auto px-2 space-y-0.5">
          {conversations.length === 0 ? (
            <p className="px-3 py-6 text-center text-xs text-[#94A3B8]">
              No conversations yet.
            </p>
          ) : (
            conversations.map((conv) => (
              <div
                key={conv.id}
                className={cn(
                  "group flex items-center justify-between rounded-lg px-2.5 py-2 text-sm transition-colors",
                  activeId === conv.id
                    ? "bg-[#EFF6FF] text-[#1D4ED8] font-medium"
                    : "text-[#334155] hover:bg-white"
                )}
              >
                <Link
                  href={`/chat/${conv.id}`}
                  onClick={onCloseMobile}
                  className="flex items-center gap-2 min-w-0 flex-1"
                >
                  <MessageSquare className="h-3.5 w-3.5 shrink-0 opacity-70" />
                  <span className="truncate">{conv.title}</span>
                </Link>
                <button
                  type="button"
                  onClick={() => onDelete(conv.id)}
                  aria-label="Delete conversation"
                  className="opacity-0 group-hover:opacity-100 p-1 text-[#94A3B8] hover:text-red-600 transition-opacity"
                >
                  <Trash2 className="h-3.5 w-3.5" />
                </button>
              </div>
            ))
          )}
        </div>

        <div className="border-t border-[#E5E7EB] p-3 space-y-2">
          {user?.role === "ADMIN" ? (
            <Link
              href="/admin"
              className="flex items-center gap-2 rounded-lg px-2.5 py-2 text-xs font-medium text-[#334155] hover:bg-white transition-colors"
            >
              <LayoutDashboard className="h-4 w-4 text-[#2563EB]" />
              Admin Portal
            </Link>
          ) : null}
          <div className="flex items-center justify-between px-2 py-1">
            <div className="min-w-0">
              <p className="text-xs font-medium text-[#111827] truncate">{user?.full_name}</p>
              <p className="text-[11px] text-[#64748B] truncate">{user?.email}</p>
            </div>
            <button
              type="button"
              onClick={onLogout}
              aria-label="Sign out"
              className="p-1.5 text-[#64748B] hover:text-[#111827]"
            >
              <LogOut className="h-4 w-4" />
            </button>
          </div>
        </div>
      </aside>
    </>
  );
}
