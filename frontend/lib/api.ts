import axios from "axios";
import { useAuthStore } from "@/lib/store";

export const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
export const WS_BASE = API_BASE.replace(/^http/, "ws");

export const api = axios.create({ baseURL: API_BASE });

api.interceptors.request.use((config) => {
  const token = useAuthStore.getState().token;
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export interface WorkflowNodeDef {
  key: string;
  name: string;
  tool: string;
  depends_on: string[];
  input_params: Record<string, any>;
  requires_approval: boolean;
  risk_score?: number;
}

export interface Workflow {
  id: string;
  title: string;
  goal: string;
  status: string;
  graph: { nodes: WorkflowNodeDef[]; edges: { source: string; target: string }[] } | null;
  created_at: string;
  updated_at: string;
}

export interface RunNode {
  id: string;
  node_key: string;
  name: string;
  tool: string;
  depends_on: string[];
  status: string;
  output: any;
  error: string | null;
  attempt: number;
  max_retries: number;
  runtime_ms: number | null;
  requires_approval: boolean;
}

export interface Run {
  id: string;
  workflow_id: string;
  status: string;
  result: any;
  error: string | null;
  started_at: string;
  finished_at: string | null;
  nodes: RunNode[];
}
