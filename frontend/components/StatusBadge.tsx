import clsx from "clsx";

const STATUS_STYLES: Record<string, string> = {
  pending: "bg-white/5 text-text-muted border-border",
  queued: "bg-white/5 text-status-queued border-border",
  running: "bg-status-running/10 text-status-running border-status-running/30 animate-pulse",
  retrying: "bg-status-running/10 text-status-running border-status-running/30",
  waiting_approval: "bg-status-waiting/10 text-status-waiting border-status-waiting/30",
  waiting: "bg-status-waiting/10 text-status-waiting border-status-waiting/30",
  success: "bg-status-success/10 text-status-success border-status-success/30",
  failed: "bg-status-failed/10 text-status-failed border-status-failed/30",
  cancelled: "bg-white/5 text-status-cancelled border-border",
  skipped: "bg-white/5 text-status-cancelled border-border",
  planning: "bg-status-waiting/10 text-status-waiting border-status-waiting/30",
};

export default function StatusBadge({ status }: { status: string }) {
  const style = STATUS_STYLES[status] || STATUS_STYLES.pending;
  return (
    <span
      className={clsx(
        "inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-medium capitalize font-mono",
        style
      )}
    >
      <span className="h-1.5 w-1.5 rounded-full bg-current" />
      {status.replace("_", " ")}
    </span>
  );
}
