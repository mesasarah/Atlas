"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useAuthStore } from "@/lib/store";
import { ensureDevSession } from "@/lib/devAuth";
import { LayoutDashboard } from "lucide-react";

export default function AppShell({ children }: { children: React.ReactNode }) {
  const { user, hydrate } = useAuthStore();
  const [ready, setReady] = useState(false);

  useEffect(() => {
    hydrate();
    ensureDevSession()
      .then(() => setReady(true))
      .catch((err) => {
        console.error("Dev auto-login failed - is the backend running?", err);
        setReady(true); // still render; pages will show their own fetch errors
      });
  }, [hydrate]);

  if (!ready) {
    return (
      <div className="min-h-screen bg-bg flex items-center justify-center text-text-muted text-sm">
        Starting session...
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-bg text-text flex">
      <aside className="w-56 border-r border-border flex flex-col shrink-0">
        <div className="px-5 py-5 font-display font-semibold text-lg border-b border-border">
          <Link href="/dashboard">Atlas AI</Link>
        </div>
        <nav className="flex-1 px-3 py-4 space-y-1">
          <Link
            href="/dashboard"
            className="flex items-center gap-2 px-3 py-2 rounded-md text-sm text-text-muted hover:text-text hover:bg-bg-raised transition-colors"
          >
            <LayoutDashboard size={16} /> Dashboard
          </Link>
        </nav>
        <div className="px-3 py-4 border-t border-border">
          <div className="px-3 py-2 text-xs text-text-muted truncate">{user?.email}</div>
        </div>
      </aside>
      <main className="flex-1 overflow-y-auto">{children}</main>
    </div>
  );
}
