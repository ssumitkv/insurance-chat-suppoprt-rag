"use client";

import { useRouter } from "next/navigation";
import { useEffect } from "react";

import { AdminSidebar } from "@/components/admin/admin-sidebar";
import { useAuth } from "@/components/providers";

export default function AdminLayout({ children }: { children: React.ReactNode }) {
  const { user, loading } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!loading && !user) {
      router.replace("/login");
    } else if (!loading && user && user.role !== "ADMIN") {
      router.replace("/chat");
    }
  }, [user, loading, router]);

  if (loading || !user || user.role !== "ADMIN") {
    return (
      <div className="flex h-screen items-center justify-center bg-white text-sm text-[#64748B]">
        Loading admin portal...
      </div>
    );
  }

  return (
    <div className="flex h-screen overflow-hidden bg-[#F8FAFC]">
      <AdminSidebar />
      <main className="flex-1 overflow-y-auto p-6 lg:p-8">{children}</main>
    </div>
  );
}
