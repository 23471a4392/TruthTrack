import { Activity } from "lucide-react";
import { formatShortDate } from "../utils/formatters";

export interface AuditEntry {
  id: string;
  action: string;
  resource_type: string;
  resource_id?: string | null;
  created_at: string;
}

export function AuditActivityPanel({ entries }: { entries: AuditEntry[] }) {
  return (
    <div className="tt-card p-5 space-y-3">
      <div className="flex items-center gap-2 border-b border-[var(--tt-border)] pb-2.5">
        <Activity className="w-4 h-4 text-[var(--tt-primary)]" />
        <h2 className="font-editorial text-lg font-bold">Recent Security &amp; Verification Activity</h2>
      </div>
      {entries.length === 0 ? (
        <p className="text-xs text-[var(--tt-muted)]">No audit events recorded yet.</p>
      ) : (
        <ul className="divide-y divide-[var(--tt-border)] text-xs">
          {entries.map((item) => (
            <li key={item.id} className="py-2 flex items-center justify-between gap-3">
              <div>
                <span className="font-mono-code font-semibold text-[var(--tt-primary)]">{item.action}</span>
                <span className="text-[var(--tt-muted)] ml-2">({item.resource_type})</span>
              </div>
              <span className="text-[var(--tt-muted)] shrink-0">{formatShortDate(item.created_at)}</span>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
