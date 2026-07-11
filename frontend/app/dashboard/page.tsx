"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api, Workflow } from "@/lib/api";
import { useAuthStore } from "@/lib/store";
import AppShell from "@/components/AppShell";
import StatusBadge from "@/components/StatusBadge";
import { Plus, Sparkles } from "lucide-react";

export default function DashboardPage() {
  const router = useRouter();
  const qc = useQueryClient();
  const token = useAuthStore((s) => s.token);
  const [goal, setGoal] = useState("");
  const [showForm, setShowForm] = useState(false);

  const { data: workflows, isLoading } = useQuery<Workflow[]>({
    queryKey: ["workflows"],
    queryFn: async () => (await api.get("/api/workflows")).data,
    enabled: !!token,
  });

  const createMutation = useMutation({
    mutationFn: async (goalText: string) =>
      (await api.post("/api/workflows", { goal: goalText })).data as Workflow,
    onSuccess: (wf) => {
      qc.invalidateQueries({ queryKey: ["workflows"] });
      router.push(`/workflows/${wf.id}`);
    },
  });

  return (
    <AppShell>
      <div className="max-w-4xl mx-auto px-8 py-10">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="font-display text-2xl font-semibold">Workflows</h1>
            <p className="text-text-muted text-sm mt-1">
              Give Atlas a goal. It plans the DAG, then you run it.
            </p>
          </div>
          <button
            onClick={() => setShowForm((s) => !s)}
            className="flex items-center gap-2 bg-accent hover:bg-accent-hover rounded-md px-4 py-2 text-sm font-medium transition-colors"
          >
            <Plus size={16} /> New workflow
          </button>
        </div>

        {showForm && (
          <div className="rounded-lg border border-border bg-bg-surface p-6 mb-8">
            <label className="flex items-center gap-2 text-sm text-text-muted mb-2">
              <Sparkles size={14} className="text-accent" /> What's the goal?
            </label>
            <textarea
              value={goal}
              onChange={(e) => setGoal(e.target.value)}
              placeholder="e.g. Research the top 5 AI agent startups and summarize their funding"
              rows={3}
              className="w-full rounded-md border border-border bg-bg px-3 py-2 text-sm outline-none focus:border-accent transition-colors resize-none"
            />
            <div className="flex justify-end gap-3 mt-3">
              <button
                onClick={() => setShowForm(false)}
                className="px-4 py-2 text-sm text-text-muted hover:text-text transition-colors"
              >
                Cancel
              </button>
              <button
                disabled={!goal.trim() || createMutation.isPending}
                onClick={() => createMutation.mutate(goal)}
                className="px-4 py-2 text-sm bg-accent hover:bg-accent-hover rounded-md font-medium transition-colors disabled:opacity-50"
              >
                {createMutation.isPending ? "Planning..." : "Generate plan"}
              </button>
            </div>
            {createMutation.isError && (
              <p className="text-status-failed text-sm mt-2">Failed to plan workflow. Try again.</p>
            )}
          </div>
        )}

        <div className="space-y-2">
          {isLoading && <p className="text-text-muted text-sm">Loading...</p>}
          {workflows?.length === 0 && !isLoading && (
            <div className="text-center py-16 text-text-muted text-sm">
              No workflows yet. Create one to see Atlas plan and run it.
            </div>
          )}
          {workflows?.map((wf) => (
            <button
              key={wf.id}
              onClick={() => router.push(`/workflows/${wf.id}`)}
              className="w-full text-left rounded-lg border border-border bg-bg-surface p-4 hover:border-accent/40 transition-colors flex items-center justify-between"
            >
              <div>
                <div className="font-medium text-sm">{wf.title}</div>
                <div className="text-text-muted text-xs mt-1 line-clamp-1">{wf.goal}</div>
              </div>
              <StatusBadge status={wf.status} />
            </button>
          ))}
        </div>
      </div>
    </AppShell>
  );
}
