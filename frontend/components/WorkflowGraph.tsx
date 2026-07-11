"use client";

import { useMemo } from "react";
import ReactFlow, { Background, Controls, Node, Edge, MarkerType } from "reactflow";
import "reactflow/dist/style.css";
import { WorkflowNodeDef } from "@/lib/api";

const STATUS_COLORS: Record<string, string> = {
  pending: "#23242D",
  queued: "#23242D",
  running: "#FBBF24",
  retrying: "#FBBF24",
  waiting_approval: "#7C5CFF",
  success: "#34D399",
  failed: "#FB7185",
  cancelled: "#54565F",
  skipped: "#54565F",
};

interface Props {
  nodes: WorkflowNodeDef[];
  edges: { source: string; target: string }[];
  nodeStatuses?: Record<string, string>;
}

export default function WorkflowGraph({ nodes, edges, nodeStatuses }: Props) {
  const { rfNodes, rfEdges } = useMemo(() => {
    const depth: Record<string, number> = {};
    const compute = (key: string, seen = new Set<string>()): number => {
      if (depth[key] !== undefined) return depth[key];
      const node = nodes.find((n) => n.key === key);
      if (!node || node.depends_on.length === 0 || seen.has(key)) return (depth[key] = 0);
      seen.add(key);
      const d = Math.max(...node.depends_on.map((d) => compute(d, seen))) + 1;
      return (depth[key] = d);
    };
    nodes.forEach((n) => compute(n.key));

    const byDepth: Record<number, string[]> = {};
    nodes.forEach((n) => {
      const d = depth[n.key] || 0;
      byDepth[d] = byDepth[d] || [];
      byDepth[d].push(n.key);
    });

    const rfNodes: Node[] = nodes.map((n) => {
      const d = depth[n.key] || 0;
      const col = byDepth[d].indexOf(n.key);
      const status = nodeStatuses?.[n.key] || "pending";
      const color = STATUS_COLORS[status] || STATUS_COLORS.pending;
      return {
        id: n.key,
        position: { x: d * 220, y: col * 110 },
        data: {
          label: (
            <div className="text-left">
              <div className="text-xs font-mono text-text-muted">{n.tool}</div>
              <div className="text-sm font-medium">{n.name}</div>
              {n.requires_approval && (
                <div className="text-[10px] text-status-waiting mt-1">requires approval</div>
              )}
            </div>
          ),
        },
        style: {
          background: "#14151C",
          border: `1.5px solid ${color}`,
          borderRadius: 8,
          padding: 10,
          width: 190,
          color: "#E6E7EB",
        },
      };
    });

    const rfEdges: Edge[] = edges.map((e, i) => ({
      id: `e-${i}`,
      source: e.source,
      target: e.target,
      animated: nodeStatuses?.[e.target] === "running",
      style: { stroke: "#23242D" },
      markerEnd: { type: MarkerType.ArrowClosed, color: "#23242D" },
    }));

    return { rfNodes, rfEdges };
  }, [nodes, edges, nodeStatuses]);

  return (
    <div style={{ height: 420 }} className="rounded-lg border border-border bg-bg-surface">
      <ReactFlow
        nodes={rfNodes}
        edges={rfEdges}
        fitView
        proOptions={{ hideAttribution: true }}
        nodesDraggable={false}
        nodesConnectable={false}
      >
        <Background color="#1A1B23" gap={20} />
        <Controls showInteractive={false} />
      </ReactFlow>
    </div>
  );
}
