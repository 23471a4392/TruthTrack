interface ConfidenceMeterProps {
  level: "high" | "medium" | "low" | string;
  score: number;
}

export function ConfidenceMeter({ level, score }: ConfidenceMeterProps) {
  const pct = Math.min(100, Math.max(0, Math.round(score * 100)));
  const barColor =
    level === "high"
      ? "bg-[var(--tt-primary)]"
      : level === "medium"
        ? "bg-[var(--tt-secondary)]"
        : "bg-[var(--tt-accent)]";

  return (
    <div className="space-y-1">
      <div className="flex items-center justify-between text-xs">
        <span className="font-semibold uppercase tracking-wider text-[var(--tt-text)]">
          Evidence Confidence: {level} ({pct}%)
        </span>
        <span className="text-[11px] text-[var(--tt-muted)]">Coverage ≠ Truth</span>
      </div>
      <div
        role="progressbar"
        aria-valuenow={pct}
        aria-valuemin={0}
        aria-valuemax={100}
        aria-label={`Confidence ${pct}%`}
        className="h-2 w-full rounded-full bg-[var(--tt-surface-muted)] overflow-hidden"
      >
        <div className={`h-full transition-all duration-300 ${barColor}`} style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}
