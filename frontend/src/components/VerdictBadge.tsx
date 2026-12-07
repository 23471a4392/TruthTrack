import { AlertTriangle, CheckCircle2, HelpCircle, MinusCircle, ShieldAlert, XCircle } from "lucide-react";

interface VerdictStyle {
  bg: string;
  text: string;
  border: string;
  icon: typeof CheckCircle2;
  tooltip: string;
}

const VERDICT_MAP: Record<string, VerdictStyle> = {
  TRUE: {
    bg: "bg-[var(--tt-primary-soft)]",
    text: "text-[var(--tt-primary)]",
    border: "border-[var(--tt-primary)]/30",
    icon: CheckCircle2,
    tooltip: "Confirmed by independent authoritative primary evidence.",
  },
  "MOSTLY TRUE": {
    bg: "bg-[var(--tt-primary-soft)]",
    text: "text-[var(--tt-primary)]",
    border: "border-[var(--tt-primary)]/25",
    icon: CheckCircle2,
    tooltip: "Core assertion is accurate with minor missing nuance or timing context.",
  },
  "PARTIALLY TRUE": {
    bg: "bg-[var(--tt-secondary-soft)]",
    text: "text-[var(--tt-secondary)]",
    border: "border-[var(--tt-secondary)]/35",
    icon: AlertTriangle,
    tooltip: "Contains accurate elements alongside disputed or incomplete details.",
  },
  MISLEADING: {
    bg: "bg-[var(--tt-accent-soft)]",
    text: "text-[var(--tt-accent)]",
    border: "border-[var(--tt-accent)]/35",
    icon: ShieldAlert,
    tooltip: "Technically selective or stripped of essential context that alters meaning.",
  },
  "MOSTLY FALSE": {
    bg: "bg-[var(--tt-danger-soft)]",
    text: "text-[var(--tt-danger)]",
    border: "border-[var(--tt-danger)]/35",
    icon: XCircle,
    tooltip: "Contradicted by primary sources on central factual points.",
  },
  FALSE: {
    bg: "bg-[var(--tt-danger-soft)]",
    text: "text-[var(--tt-danger)]",
    border: "border-[var(--tt-danger)]/40",
    icon: XCircle,
    tooltip: "Directly refuted by authoritative empirical or official records.",
  },
  UNVERIFIED: {
    bg: "bg-[var(--tt-surface-muted)]",
    text: "text-[var(--tt-muted)]",
    border: "border-[var(--tt-border)]",
    icon: HelpCircle,
    tooltip: "No decisive confirming or refuting evidence was matched.",
  },
  "INSUFFICIENT EVIDENCE": {
    bg: "bg-[var(--tt-surface-muted)]",
    text: "text-[var(--tt-muted)]",
    border: "border-[var(--tt-border)]",
    icon: MinusCircle,
    tooltip: "Available sources do not cover this assertion reliably.",
  },
};

export function getVerdictDescription(verdict?: string | null): string {
  const key = (verdict || "UNVERIFIED").toUpperCase();
  return (VERDICT_MAP[key] || VERDICT_MAP.UNVERIFIED).tooltip;
}

export function VerdictBadge({ verdict, size = "sm" }: { verdict?: string | null; size?: "sm" | "md" }) {
  const key = (verdict || "UNVERIFIED").toUpperCase();
  const style = VERDICT_MAP[key] || VERDICT_MAP.UNVERIFIED;
  const Icon = style.icon;
  const pad = size === "md" ? "px-2.5 py-1 text-xs" : "px-2 py-0.5 text-[11px]";

  return (
    <span
      role="status"
      tabIndex={0}
      title={style.tooltip}
      aria-label={`Verdict: ${key}. ${style.tooltip}`}
      className={`inline-flex items-center gap-1.5 rounded border font-semibold tracking-wide uppercase focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--tt-primary)]/60 ${pad} ${style.bg} ${style.text} ${style.border}`}
    >
      <Icon aria-hidden="true" className={size === "md" ? "w-3.5 h-3.5" : "w-3 h-3"} />
      {key}
    </span>
  );
}

export function ImportanceBadge({ importance }: { importance: string }) {
  const level = importance.toLowerCase();
  const cls =
    level === "high"
      ? "bg-[var(--tt-accent-soft)] text-[var(--tt-accent)] border-[var(--tt-accent)]/30"
      : level === "medium"
        ? "bg-[var(--tt-secondary-soft)] text-[var(--tt-secondary)] border-[var(--tt-secondary)]/30"
        : "bg-[var(--tt-surface-muted)] text-[var(--tt-muted)] border-[var(--tt-border)]";
  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded border text-[11px] font-medium uppercase tracking-wider ${cls}`}>
      {importance} priority
    </span>
  );
}
