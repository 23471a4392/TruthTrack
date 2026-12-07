import { useState } from "react";
import { HelpCircle, X } from "lucide-react";
import { VerdictBadge } from "./VerdictBadge";
import { VERDICT_OPTIONS } from "../types";

const DESCRIPTIONS: Record<string, string> = {
  TRUE: "Confirmed by independent authoritative primary evidence.",
  "MOSTLY TRUE": "Core assertion is accurate with minor missing timing or scope context.",
  "PARTIALLY TRUE": "Mixes accurate elements with disputed or incomplete assertions.",
  MISLEADING: "Selectively frames facts or omits critical context that alters meaning.",
  "MOSTLY FALSE": "Contradicted by primary sources on central factual points.",
  FALSE: "Directly refuted by authoritative empirical or official records.",
  UNVERIFIED: "No decisive confirming or refuting evidence was matched.",
  "INSUFFICIENT EVIDENCE": "Available records do not cover this claim reliably.",
};

export function VerdictLegend() {
  const [open, setOpen] = useState(false);

  return (
    <>
      <button
        type="button"
        onClick={() => setOpen(true)}
        className="tt-btn-secondary px-3 py-1.5 text-xs inline-flex items-center gap-1.5"
      >
        <HelpCircle className="w-3.5 h-3.5" /> Verdict Guide
      </button>

      {open && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4" role="dialog" aria-modal="true">
          <div className="tt-card max-w-xl w-full p-5 space-y-4 max-h-[85vh] overflow-y-auto">
            <div className="flex items-center justify-between border-b border-[var(--tt-border)] pb-2.5">
              <h3 className="font-editorial text-lg font-bold">TruthTrack Verification Standards</h3>
              <button type="button" onClick={() => setOpen(false)} aria-label="Close verdict guide">
                <X className="w-4 h-4" />
              </button>
            </div>
            <div className="space-y-2.5">
              {VERDICT_OPTIONS.map((v) => (
                <div key={v} className="flex flex-col sm:flex-row sm:items-center gap-2 p-2.5 rounded bg-[var(--tt-bg)] border border-[var(--tt-border)]">
                  <div className="shrink-0">
                    <VerdictBadge verdict={v} />
                  </div>
                  <p className="text-xs text-[var(--tt-muted)]">{DESCRIPTIONS[v]}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </>
  );
}
