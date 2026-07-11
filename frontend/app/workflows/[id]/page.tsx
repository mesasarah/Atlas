"use client";

import { useParams, useRouter } from "next/navigation";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api, Workflow, Run } from "@/lib/api";
import { useAuthStore } from "@/lib/store";
import AppShell from "@/components/AppShell";
import WorkflowGraph from "@/components/WorkflowGraph";
import StatusBadge from "@/components/StatusBadge";
import { Play } from "lucide-react";

export default function WorkflowDetailPage() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const qc = useQueryClient();
  const token = useAuthStore((s) => s.token);

  const { data: workflow } = useQuery<Workflow>({
    queryKey: ["workflow", id],
    queryFn: async () => (await api.get(`/api/workflows/${id}`)).data,
    enabled: !!token,
  });

  const { data: runs } = useQuery<Run[]>({
    queryKey: ["runs", id],
    queryFn: async () => (await api.get(`/api/workflows/${id}/runs`)).data,
    refetchInterval: 4000,
    enabled: !!token,
  });

  const runMutation = useMutation({
    mutationFn: async () => (await api.post(`/api/workflows/${id}/runs`)).data as Run,
    onSuccess: (run) => {
      qc.invalidateQueries({ queryKey: ["runs", id] });
      router.push(`/runs/${run.id}`);
    },
  });

  if (!workflow) {
    return (
      <AppShell>
        <div className="p-10 text-text-muted text-sm">Loading...</div>
      </AppShell>
    );
  }

  return (
    <AppShell>
      <div className="max-w-4xl mx-auto px-8 py-10">
        <div className="flex items-start justify-between mb-2">
          <div>
            <h1 className="font-display text-2xl font-semibold">{workflow.title}</h1>
            <p className="text-text-muted text-sm mt-1 max-w-xl">{workflow.goal}</p>
          </div>
          <button
            onClick={() => runMutation.mutate()}
            disabled={runMutation.isPending}
            className="flex items-center gap-2 bg-accent hover:bg-accent-hover rounded-md px-4 py-2 text-sm font-medium transition-colors disabled:opacity-50 shrink-0"
          >
            <Play size={16} /> {runMutation.isPending ? "Starting..." : "Run workflow"}
          </button>
        </div>

        <div className="mt-6">
          {workflow.graph && (
            <WorkflowGraph nodes={workflow.graph.nodes} edges={workflow.graph.edges} />
          )}
        </div>

        <h2 className="font-display font-semibold mt-10 mb-3">Runs</h2>
        <div className="space-y-2">
          {runs?.length === 0 && (
            <p className="text-text-muted text-sm">No runs yet. Start one above.</p>
          )}
          {runs?.map((run) => (
            <button
              key={run.id}
              onClick={() => router.push(`/runs/${run.id}`)}
              className="w-full text-left rounded-lg border border-border bg-bg-surface p-4 hover:border-accent/40 transition-colors flex items-center justify-between"
            >
              <div className="font-mono text-xs text-text-muted">{run.id.slice(0, 8)}</div>
              <div className="text-xs text-text-muted">{new Date(run.started_at).toLocaleString()}</div>
              <StatusBadge status={run.status} />
            </button>
          ))}
        </div>
      </div>
    </AppShell>
  );
}
