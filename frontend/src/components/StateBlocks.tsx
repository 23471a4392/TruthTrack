import React from "react";
import { AlertCircle, FileSearch } from "lucide-react";

export function SkeletonRows({ count = 4 }: { count?: number }) {
  return (
    <div className="space-y-3" aria-busy="true" aria-label="Loading content">
      {Array.from({ length: count }).map((_, i) => (
        <div key={i} className="tt-card p-4 animate-pulse space-y-2.5">
          <div className="h-4 w-2/3 rounded bg-[var(--tt-surface-muted)]" />
          <div className="h-3 w-full rounded bg-[var(--tt-surface-muted)]" />
          <div className="h-3 w-1/2 rounded bg-[var(--tt-surface-muted)]" />
        </div>
      ))}
    </div>
  );
}

export function ErrorBanner({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div
      role="alert"
      className="tt-card p-4 border-l-4 border-l-[var(--tt-danger)] flex flex-col sm:flex-row sm:items-center justify-between gap-3"
    >
      <div className="flex items-start gap-2.5 text-sm">
        <AlertCircle className="w-4 h-4 mt-0.5 shrink-0 text-[var(--tt-danger)]" />
        <span>{message}</span>
      </div>
      {onRetry && (
        <button type="button" onClick={onRetry} className="tt-btn-secondary px-3 py-1.5 text-xs shrink-0">
          Retry
        </button>
      )}
    </div>
  );
}

export function EmptyState({
  title,
  description,
  action,
}: {
  title: string;
  description: string;
  action?: React.ReactNode;
}) {
  return (
    <div className="tt-card p-8 text-center space-y-3">
      <div className="w-10 h-10 mx-auto rounded-md bg-[var(--tt-surface-muted)] flex items-center justify-center text-[var(--tt-muted)]">
        <FileSearch className="w-5 h-5" />
      </div>
      <h3 className="font-editorial text-lg font-semibold">{title}</h3>
      <p className="text-sm text-[var(--tt-muted)] max-w-md mx-auto">{description}</p>
      {action && <div className="pt-2">{action}</div>}
    </div>
  );
}
