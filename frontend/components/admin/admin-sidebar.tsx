"use client";

import {
  ArrowLeft,
  BarChart3,
  FileText,
  FlaskConical,
  LayoutDashboard,
  LogOut,
  ShieldCheck,
} from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";

import { useAuth } from "@/components/providers";
import { cn } from "@/lib/utils";

const NAV_ITEMS = [
  { href: "/admin", label: "Dashboard", icon: LayoutDashboard, exact: true },
  { href: "/admin/documents", label: "Documents", icon: FileText, exact: false },
  { href: "/admin/playground", label: "RAG Playground", icon: FlaskConical, exact: false },
  { href: "/admin/analytics", label: "Analytics", icon: BarChart3, exact: false },
];

export function AdminSidebar() {
  const pathname = usePathname();
  const { user, logout } = useAuth();

  return (
    <aside className="flex w-60 shrink-0 flex-col border-r border-[#E5E7EB] bg-[#F8FAFC]">
      <div className="flex h-14 items-center gap-2 border-b border-[#E5E7EB] px-4 font-semibold text-[#111827]">
        <ShieldCheck className="h-5 w-5 text-[#2563EB]" />
        <span>InsureAI Admin</span>
      </div>

      <nav className="flex-1 p-3 space-y-1">
        {NAV_ITEMS.map((item) => {
          const active = item.exact
            ? pathname === item.href
            : pathname.startsWith(item.href);
          const Icon = item.icon;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "flex items-center gap-2.5 rounded-lg px-3 py-2 text-sm font-medium transition-colors",
                active
                  ? "bg-[#EFF6FF] text-[#1D4ED8]"
                  : "text-[#475569] hover:bg-white hover:text-[#111827]"
              )}
            >
              <Icon className="h-4 w-4" />
              {item.label}
            </Link>
          );
        })}
      </nav>

      <div className="border-t border-[#E5E7EB] p-3 space-y-2">
        <Link
          href="/chat"
          className="flex items-center gap-2 rounded-lg px-3 py-2 text-xs font-medium text-[#475569] hover:bg-white hover:text-[#111827]"
        >
          <ArrowLeft className="h-3.5 w-3.5" />
          Back to Chat
        </Link>
        <div className="flex items-center justify-between px-2 py-1">
          <div className="min-w-0">
            <p className="text-xs font-medium text-[#111827] truncate">{user?.full_name}</p>
            <p className="text-[11px] text-[#64748B] truncate">{user?.role}</p>
          </div>
          <button
            type="button"
            onClick={logout}
            aria-label="Sign out"
            className="p-1.5 text-[#64748B] hover:text-[#111827]"
          >
            <LogOut className="h-4 w-4" />
          </button>
        </div>
      </div>
    </aside>
  );
}
