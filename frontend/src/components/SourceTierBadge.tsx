import { Building2, FileCheck2, Newspaper } from "lucide-react";

const TIER_CONFIG: Record<string, { label: string; cls: string; icon: typeof Building2; title: string }> = {
  primary: {
    label: "Primary Source",
    cls: "bg-[var(--tt-primary-soft)] text-[var(--tt-primary)] border-[var(--tt-primary)]/30",
    icon: Building2,
    title: "Official institution, peer-reviewed research, or government agency record",
  },
  factcheck: {
    label: "Fact-Check Registry",
    cls: "bg-[var(--tt-secondary-soft)] text-[var(--tt-secondary)] border-[var(--tt-secondary)]/35",
    icon: FileCheck2,
    title: "Independent fact-checking organization review",
  },
  secondary: {
    label: "Secondary Reporting",
    cls: "bg-[var(--tt-surface-muted)] text-[var(--tt-muted)] border-[var(--tt-border)]",
    icon: Newspaper,
    title: "Secondary journalistic report or analytical summary",
  },
};

export function SourceTierBadge({ tier }: { tier: string }) {
  const cfg = TIER_CONFIG[tier.toLowerCase()] || TIER_CONFIG.secondary;
  const Icon = cfg.icon;
  return (
    <span
      title={cfg.title}
      className={`inline-flex items-center gap-1 px-2 py-0.5 rounded border font-mono-code text-[10px] uppercase tracking-wider font-semibold ${cfg.cls}`}
    >
      <Icon aria-hidden="true" className="w-3 h-3" />
      {cfg.label}
    </span>
  );
}
