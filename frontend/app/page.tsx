"use client";

import Link from "next/link";
import { motion } from "framer-motion";

const NODES = [
  { x: 60, y: 140, label: "goal" },
  { x: 220, y: 60, label: "plan" },
  { x: 220, y: 220, label: "search" },
  { x: 400, y: 60, label: "verify" },
  { x: 400, y: 220, label: "execute" },
  { x: 560, y: 140, label: "result" },
];

const EDGES: [number, number][] = [
  [0, 1],
  [0, 2],
  [1, 3],
  [2, 4],
  [3, 5],
  [4, 5],
];

function DagHero() {
  return (
    <svg viewBox="0 0 620 280" className="w-full max-w-2xl mx-auto">
      {EDGES.map(([a, b], i) => {
        const na = NODES[a];
        const nb = NODES[b];
        return (
          <motion.line
            key={i}
            x1={na.x}
            y1={na.y}
            x2={nb.x}
            y2={nb.y}
            stroke="#23242D"
            strokeWidth={2}
            initial={{ pathLength: 0 }}
            animate={{ pathLength: 1 }}
            transition={{ duration: 0.6, delay: 0.15 * i, ease: "easeInOut" }}
          />
        );
      })}
      {EDGES.map(([a, b], i) => {
        const na = NODES[a];
        const nb = NODES[b];
        return (
          <motion.circle
            key={`pulse-${i}`}
            r={3}
            fill="#7C5CFF"
            initial={{ opacity: 0 }}
            animate={{
              opacity: [0, 1, 0],
              cx: [na.x, nb.x],
              cy: [na.y, nb.y],
            }}
            transition={{
              duration: 1.4,
              delay: 1.2 + i * 0.25,
              repeat: Infinity,
              repeatDelay: 2.5,
              ease: "easeInOut",
            }}
          />
        );
      })}
      {NODES.map((n, i) => (
        <motion.g
          key={i}
          initial={{ opacity: 0, scale: 0.6 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.4, delay: 0.15 * i + 0.3 }}
        >
          <circle cx={n.x} cy={n.y} r={22} fill="#14151C" stroke="#7C5CFF" strokeWidth={1.5} />
          <text
            x={n.x}
            y={n.y + 40}
            textAnchor="middle"
            fill="#8B8D98"
            fontSize="12"
            fontFamily="JetBrains Mono, monospace"
          >
            {n.label}
          </text>
        </motion.g>
      ))}
    </svg>
  );
}

const FEATURES = [
  {
    title: "Plan",
    body: "A goal in plain English is decomposed into a dependency graph of typed, tool-bound steps.",
  },
  {
    title: "Execute",
    body: "Independent branches run concurrently. Code runs sandboxed in network-isolated containers.",
  },
  {
    title: "Approve",
    body: "Any step that spends money, deletes data, or publishes externally pauses for a human decision.",
  },
  {
    title: "Retry",
    body: "Failures back off exponentially and retry automatically before a step is marked failed.",
  },
  {
    title: "Audit",
    body: "Every decision, tool call, and outcome is logged and replayable after the fact.",
  },
  {
    title: "Resume",
    body: "A run picks back up exactly where it paused — after approval, after a crash, after a break.",
  },
];

export default function LandingPage() {
  return (
    <main className="min-h-screen bg-bg text-text font-body">
      <nav className="flex items-center justify-between px-8 py-6 max-w-6xl mx-auto">
        <div className="font-display font-semibold text-lg tracking-tight">Atlas AI</div>
        <Link
          href="/dashboard"
          className="px-4 py-2 text-sm bg-accent hover:bg-accent-hover rounded-md transition-colors font-medium"
        >
          Open dashboard
        </Link>
      </nav>

      <section className="max-w-4xl mx-auto text-center px-6 pt-16 pb-8">
        <h1 className="font-display text-4xl md:text-6xl font-semibold tracking-tight leading-tight">
          Give it a goal.
          <br />
          <span className="text-accent">Watch the graph run.</span>
        </h1>
        <p className="mt-6 text-text-muted text-lg max-w-2xl mx-auto">
          Atlas AI turns a plain-language goal into an executable dependency graph —
          then plans, runs, pauses for approval, retries failures, and logs every
          decision along the way.
        </p>
        <div className="mt-8 flex gap-4 justify-center">
          <Link
            href="/dashboard"
            className="px-6 py-3 bg-accent hover:bg-accent-hover rounded-md font-medium shadow-glow transition-colors"
          >
            Start building
          </Link>
        </div>
      </section>

      <section className="px-6 py-8">
        <DagHero />
      </section>

      <section className="max-w-5xl mx-auto px-6 py-20 grid grid-cols-1 md:grid-cols-3 gap-6">
        {FEATURES.map((f) => (
          <div
            key={f.title}
            className="rounded-lg border border-border bg-bg-surface p-6 hover:border-accent/40 transition-colors"
          >
            <div className="font-display font-semibold text-text mb-2">{f.title}</div>
            <div className="text-sm text-text-muted leading-relaxed">{f.body}</div>
          </div>
        ))}
      </section>

      <footer className="border-t border-border py-8 text-center text-text-faint text-sm font-mono">
        Atlas AI — the execution engine for autonomous AI agents.
      </footer>
    </main>
  );
}