"use client";

import { useMemo, useState } from "react";
import { useParams } from "next/navigation";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api, Run, Workflow } from "@/lib/api";
import { useAuthStore } from "@/lib/store";
import AppShell from "@/components/AppShell";
import StatusBadge from "@/components/StatusBadge";
import WorkflowGraph from "@/components/WorkflowGraph";
import { useRunSocket } from "@/lib/useRunSocket";
import { Check, X } from "lucide-react";

interface Approval {
  id: string;
  run_id: string;
  node_key: string;
  reason: string;
  status: string;
  requested_at: string;
}

interface LogEntry {
  id: string;
  node_key: string | null;
  level: string;
  message: string;
  created_at: string;
}

export default function RunDetailPage() {
  const { id } = useParams<{ id: string }>();
  const qc = useQueryClient();
  const events = useRunSocket(id);
  const token = useAuthStore((s) => s.token);

  const { data: run } = useQuery<Run>({
    queryKey: ["run", id],
    queryFn: async () => (await api.get(`/api/runs/${id}`)).data,
    refetchInterval: 5000,
    enabled: !!token,
  });

  const { data: workflow } = useQuery<Workflow>({
    queryKey: ["workflow", run?.workflow_id],
    queryFn: async () => (await api.get(`/api/workflows/${run!.workflow_id}`)).data,
    enabled: !!token && !!run?.workflow_id,
  });

  const { data: logs } = useQuery<LogEntry[]>({
    queryKey: ["logs", id],
    queryFn: async () => (await api.get(`/api/runs/${id}/logs`)).data,
    refetchInterval: 4000,
    enabled: !!token,
  });

  const { data: approvals } = useQuery<Approval[]>({
    queryKey: ["approvals", id],
    queryFn: async () => (await api.get(`/api/runs/${id}/approvals`)).data,
    refetchInterval: 4000,
    enabled: !!token,
  });

  const decide = useMutation({
    mutationFn: async ({ approvalId, decision }: { approvalId: string; decision: string }) =>
      api.post(`/api/approvals/${approvalId}/decide`, { decision }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["run", id] });
      qc.invalidateQueries({ queryKey: ["approvals", id] });
      qc.invalidateQueries({ queryKey: ["logs", id] });
    },
  });

  // Merge live websocket node statuses on top of the last fetched run snapshot
  const liveStatuses = useMemo(() => {
    const map: Record<string, string> = {};
    run?.nodes.forEach((n) => (map[n.node_key] = n.status));
    events.forEach((e) => {
      if (e.type === "node_update") map[e.node_key] = e.status;
    });
    return map;
  }, [run, events]);

  const runStatus = useMemo(() => {
    const runEvents = events.filter((e) => e.type === "run_update");
    return runEvents.length ? runEvents[runEvents.length - 1].status : run?.status;
  }, [events, run]);

  const pendingApprovals = approvals?.filter((a) => a.status === "pending") || [];

  if (!run || !workflow) {
    return (
      <AppShell>
        <div className="p-10 text-text-muted text-sm">Loading...</div>
      </AppShell>
    );
  }

  return (
    <AppShell>
      <div className="max-w-4xl mx-auto px-8 py-10">
        <div className="flex items-center justify-between mb-2">
          <div>
            <h1 className="font-display text-2xl font-semibold">{workflow.title}</h1>
            <p className="text-text-muted text-xs font-mono mt-1">run {run.id}</p>
          </div>
          {runStatus && <StatusBadge status={runStatus} />}
        </div>

        {workflow.graph && (
          <div className="mt-6">
            <WorkflowGraph
              nodes={workflow.graph.nodes}
              edges={workflow.graph.edges}
              nodeStatuses={liveStatuses}
            />
          </div>
        )}

        {pendingApprovals.length > 0 && (
          <div className="mt-8 space-y-3">
            <h2 className="font-display font-semibold text-status-waiting">Waiting on you</h2>
            {pendingApprovals.map((a) => (
              <div
                key={a.id}
                className="rounded-lg border border-status-waiting/30 bg-status-waiting/5 p-4"
              >
                <div className="text-sm mb-1 font-medium">{a.node_key}</div>
                <div className="text-text-muted text-sm mb-3">{a.reason}</div>
                <div className="flex gap-2">
                  <button
                    onClick={() => decide.mutate({ approvalId: a.id, decision: "approve" })}
                    className="flex items-center gap-1.5 px-3 py-1.5 rounded-md bg-status-success/10 text-status-success border border-status-success/30 text-xs font-medium hover:bg-status-success/20 transition-colors"
                  >
                    <Check size={14} /> Approve
                  </button>
                  <button
                    onClick={() => decide.mutate({ approvalId: a.id, decision: "reject" })}
                    className="flex items-center gap-1.5 px-3 py-1.5 rounded-md bg-status-failed/10 text-status-failed border border-status-failed/30 text-xs font-medium hover:bg-status-failed/20 transition-colors"
                  >
                    <X size={14} /> Reject
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}

        <h2 className="font-display font-semibold mt-10 mb-3">Timeline</h2>
        <div className="space-y-2 mb-10">
          {run.nodes.map((n) => (
            <div
              key={n.node_key}
              className="flex items-center justify-between rounded-lg border border-border bg-bg-surface px-4 py-3"
            >
              <div>
                <div className="text-sm font-medium">{n.name}</div>
                <div className="text-xs text-text-muted font-mono">
                  {n.tool} {n.attempt > 0 && `· attempt ${n.attempt}`}
                  {n.runtime_ms != null && ` · ${n.runtime_ms}ms`}
                </div>
              </div>
              <StatusBadge status={liveStatuses[n.node_key] || n.status} />
            </div>
          ))}
        </div>

        <h2 className="font-display font-semibold mb-3">Audit log</h2>
        <div className="rounded-lg border border-border bg-bg-surface p-4 font-mono text-xs space-y-1.5 max-h-96 overflow-y-auto scrollbar-thin">
          {logs?.length === 0 && <p className="text-text-muted">No log entries yet.</p>}
          {logs?.map((l) => (
            <div key={l.id} className="flex gap-3">
              <span className="text-text-faint shrink-0">
                {new Date(l.created_at).toLocaleTimeString()}
              </span>
              <span
                className={
                  l.level === "error"
                    ? "text-status-failed"
                    : l.level === "warn"
                    ? "text-status-running"
                    : l.level === "decision"
                    ? "text-accent"
                    : "text-text-muted"
                }
              >
                {l.message}
              </span>
            </div>
          ))}
        </div>
      </div>
    </AppShell>
  );
}
