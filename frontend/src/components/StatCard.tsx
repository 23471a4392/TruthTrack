import type { LucideIcon } from "lucide-react";

interface StatCardProps {
  label: string;
  value: string | number;
  icon: LucideIcon;
  hint?: string;
  tone?: "default" | "primary" | "secondary" | "accent" | "danger";
}

const TONE_CLASSES: Record<NonNullable<StatCardProps["tone"]>, string> = {
  default: "text-[var(--tt-text)]",
  primary: "text-[var(--tt-primary)]",
  secondary: "text-[var(--tt-secondary)]",
  accent: "text-[var(--tt-accent)]",
  danger: "text-[var(--tt-danger)]",
};

export function StatCard({ label, value, icon: Icon, hint, tone = "default" }: StatCardProps) {
  return (
    <div className="tt-card p-3.5 space-y-1">
      <div className="flex items-center justify-between gap-2 text-xs text-[var(--tt-muted)]">
        <span className="truncate font-medium">{label}</span>
        <Icon aria-hidden="true" className={`w-3.5 h-3.5 shrink-0 ${TONE_CLASSES[tone]}`} />
      </div>
      <p className={`font-editorial text-2xl font-bold ${TONE_CLASSES[tone]}`}>{value}</p>
      {hint && <p className="text-[11px] text-[var(--tt-muted)] truncate">{hint}</p>}
    </div>
  );
}
