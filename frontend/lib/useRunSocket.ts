"use client";

import { useEffect, useRef, useState } from "react";
import { WS_BASE } from "@/lib/api";

export interface NodeUpdateEvent {
  type: "node_update";
  node_key: string;
  status: string;
  output: any;
  error: string | null;
  attempt: number;
}

export interface RunUpdateEvent {
  type: "run_update";
  status: string;
  result?: any;
  error?: string;
}

export type RunEvent = NodeUpdateEvent | RunUpdateEvent;

export function useRunSocket(runId: string | undefined) {
  const [events, setEvents] = useState<RunEvent[]>([]);
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    if (!runId) return;
    const ws = new WebSocket(`${WS_BASE}/ws/runs/${runId}`);
    wsRef.current = ws;

    ws.onmessage = (msg) => {
      try {
        const event: RunEvent = JSON.parse(msg.data);
        setEvents((prev) => [...prev, event]);
      } catch {
        // ignore malformed frames
      }
    };

    return () => {
      ws.close();
    };
  }, [runId]);

  return events;
}
