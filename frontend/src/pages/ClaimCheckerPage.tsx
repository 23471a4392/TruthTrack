import React, { useState } from "react";
import { Link } from "react-router-dom";
import { useMutation } from "@tanstack/react-query";
import {
  ArrowRight,
  CheckCircle2,
  ExternalLink,
  Loader2,
  MessageSquare,
  ShieldCheck,
  XCircle,
} from "lucide-react";
import { apiRequest } from "../api/client";
import { VerdictBadge } from "../components/VerdictBadge";
import { useToast } from "../hooks/useToast";
import type { ArticleDetail, FollowupAnswer } from "../types";

const EXAMPLE_CLAIMS = [
  "India has the world's largest population.",
  "Childhood vaccines including MMR cause autism in children.",
  "2024 was confirmed as the warmest year on record at around 1.55°C above pre-industrial levels.",
  "Antibiotics effectively cure viral infections like the common cold.",
];

export function ClaimCheckerPage() {
  const { notify } = useToast();
  const [claimText, setClaimText] = useState("");
  const [context, setContext] = useState("");
  const [result, setResult] = useState<ArticleDetail | null>(null);
  const [followupQ, setFollowupQ] = useState("");
  const [qaHistory, setQaHistory] = useState<FollowupAnswer[]>([]);
  const [errorMsg, setErrorMsg] = useState("");

  const verifyMut = useMutation({
    mutationFn: () =>
      apiRequest<ArticleDetail>("/claims/verify-single", {
        method: "POST",
        body: JSON.stringify({ claim_text: claimText.trim(), context: context.trim() || undefined }),
      }),
    onSuccess: (data) => {
      setResult(data);
      setQaHistory([]);
      notify("success", "Claim verification completed.");
    },
    onError: (err: Error) => {
      setErrorMsg(err.message);
      notify("error", err.message);
    },
  });

  const followupMut = useMutation({
    mutationFn: ({ claimId, question }: { claimId: string; question: string }) =>
      apiRequest<FollowupAnswer>(`/claims/${claimId}/followup`, {
        method: "POST",
        body: JSON.stringify({ question }),
      }),
    onSuccess: (ans) => {
      setQaHistory((prev) => [...prev, ans]);
      setFollowupQ("");
    },
    onError: (err: Error) => notify("error", err.message),
  });

  const handleVerify = (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMsg("");
    if (claimText.trim().length < 6) {
      setErrorMsg("Please enter a factual claim of at least 6 characters.");
      return;
    }
    verifyMut.mutate();
  };

  const primaryClaim = result?.claims?.[0];
  const vr = primaryClaim?.verification_result;
  const supporting = primaryClaim?.evidence_matches.filter((m) => m.stance === "supporting") || [];
  const contradicting = primaryClaim?.evidence_matches.filter((m) => m.stance === "contradicting") || [];

  return (
    <div className="space-y-6 max-w-4xl">
      <div>
        <p className="text-xs uppercase tracking-widest font-semibold text-[var(--tt-secondary)]">
          Standalone Statement Verification
        </p>
        <h1 className="font-editorial text-2xl sm:text-3xl font-bold mt-1">Individual Claim Checker</h1>
        <p className="text-sm text-[var(--tt-muted)] mt-1">
          Submit any factual statement to extract entities, search credible primary records, weigh supporting vs. contradicting sources, and ask follow-up questions.
        </p>
      </div>

      <div className="tt-card p-5 space-y-4">
        <form onSubmit={handleVerify} className="space-y-3">
          <div>
            <label htmlFor="single-claim-input" className="block text-xs font-semibold uppercase tracking-wider text-[var(--tt-muted)] mb-1">
              Statement to Verify *
            </label>
            <textarea
              id="single-claim-input"
              rows={3}
              value={claimText}
              onChange={(e) => setClaimText(e.target.value)}
              placeholder='e.g. "India has the world&#39;s largest population."'
              className="tt-input w-full px-3.5 py-2.5 text-sm"
            />
          </div>

          <div>
            <label htmlFor="single-claim-context" className="block text-xs font-semibold uppercase tracking-wider text-[var(--tt-muted)] mb-1">
              Optional Source or Context
            </label>
            <input
              id="single-claim-context"
              type="text"
              value={context}
              onChange={(e) => setContext(e.target.value)}
              placeholder="Where was this claim made? (optional)"
              className="tt-input w-full px-3.5 py-2 text-sm"
            />
          </div>

          {errorMsg && (
            <div role="alert" className="text-xs text-[var(--tt-danger)] bg-[var(--tt-danger-soft)] px-3 py-2 rounded">
              {errorMsg}
            </div>
          )}

          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex flex-wrap gap-1.5">
              {EXAMPLE_CLAIMS.map((ex) => (
                <button
                  key={ex}
                  type="button"
                  onClick={() => {
                    setClaimText(ex);
                    setErrorMsg("");
                  }}
                  className="text-[11px] px-2.5 py-1 rounded border border-[var(--tt-border)] hover:bg-[var(--tt-surface-muted)] text-[var(--tt-muted)]"
                >
                  Try: {ex.slice(0, 34)}...
                </button>
              ))}
            </div>
            <button type="submit" disabled={verifyMut.isPending} className="tt-btn-primary px-5 py-2 text-sm inline-flex items-center gap-2">
              {verifyMut.isPending && <Loader2 className="w-4 h-4 animate-spin" />}
              {verifyMut.isPending ? "Verifying..." : "Verify Claim"}
            </button>
          </div>
        </form>
      </div>

      {primaryClaim && (
        <div className="tt-card p-5 space-y-5">
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[var(--tt-border)] pb-3">
            <div className="space-y-1">
              <span className="text-xs font-mono-code text-[var(--tt-secondary)] font-semibold">
                {primaryClaim.category} • {primaryClaim.claim_code}
              </span>
              <h2 className="font-editorial text-xl font-bold">{primaryClaim.simplified_claim}</h2>
            </div>
            <VerdictBadge verdict={vr?.verdict} size="md" />
          </div>

          {primaryClaim.entities.length > 0 && (
            <div className="flex flex-wrap gap-1.5">
              {primaryClaim.entities.map((e) => (
                <span key={e.id} className="font-mono-code text-[11px] px-2 py-0.5 rounded bg-[var(--tt-bg)] border border-[var(--tt-border)]">
                  {e.entity_type}: {e.entity_text}
                </span>
              ))}
            </div>
          )}

          {vr && (
            <div className="p-4 rounded bg-[var(--tt-bg)] border border-[var(--tt-border)] space-y-2 text-sm">
              <div className="flex items-center justify-between text-xs">
                <span className="font-semibold text-[var(--tt-primary)] inline-flex items-center gap-1">
                  <ShieldCheck className="w-3.5 h-3.5" />
                  Confidence: {vr.confidence_level.toUpperCase()} ({Math.round(vr.confidence_score * 100)}%)
                </span>
                <Link to={`/reports/${result.id}`} className="text-[var(--tt-primary)] font-semibold hover:underline inline-flex items-center gap-1">
                  Open Full Report <ArrowRight className="w-3 h-3" />
                </Link>
              </div>
              <p className="leading-relaxed">{vr.explanation}</p>
              {vr.missing_context && (
                <p className="text-xs text-[var(--tt-accent)] bg-[var(--tt-accent-soft)] px-2.5 py-1.5 rounded">
                  <strong>Missing Context:</strong> {vr.missing_context}
                </p>
              )}
              <p className="text-xs text-[var(--tt-muted)]">
                <strong>Limitations:</strong> {vr.limitations}
              </p>
            </div>
          )}

          <div className="grid md:grid-cols-2 gap-3">
            <div className="p-3.5 rounded border border-[var(--tt-primary)]/25 bg-[var(--tt-primary-soft)]/20 space-y-2">
              <p className="text-xs font-bold uppercase tracking-wider text-[var(--tt-primary)] flex items-center gap-1.5">
                <CheckCircle2 className="w-3.5 h-3.5" /> Supporting Sources ({supporting.length})
              </p>
              {supporting.length === 0 ? (
                <p className="text-xs text-[var(--tt-muted)]">No supporting primary evidence found.</p>
              ) : (
                supporting.map((m) => (
                  <div key={m.id} className="p-2.5 rounded bg-[var(--tt-surface)] border border-[var(--tt-border)] text-xs space-y-1">
                    <div className="font-semibold">{m.source.publisher}</div>
                    <a href={m.source.url} target="_blank" rel="noopener noreferrer" className="text-[var(--tt-primary)] hover:underline inline-flex items-center gap-1">
                      {m.source.title} <ExternalLink className="w-3 h-3" />
                    </a>
                    <p className="text-[var(--tt-muted)]">&ldquo;{m.excerpt}&rdquo;</p>
                  </div>
                ))
              )}
            </div>

            <div className="p-3.5 rounded border border-[var(--tt-danger)]/25 bg-[var(--tt-danger-soft)]/20 space-y-2">
              <p className="text-xs font-bold uppercase tracking-wider text-[var(--tt-danger)] flex items-center gap-1.5">
                <XCircle className="w-3.5 h-3.5" /> Contradicting Sources ({contradicting.length})
              </p>
              {contradicting.length === 0 ? (
                <p className="text-xs text-[var(--tt-muted)]">No contradicting evidence found.</p>
              ) : (
                contradicting.map((m) => (
                  <div key={m.id} className="p-2.5 rounded bg-[var(--tt-surface)] border border-[var(--tt-border)] text-xs space-y-1">
                    <div className="font-semibold">{m.source.publisher}</div>
                    <a href={m.source.url} target="_blank" rel="noopener noreferrer" className="text-[var(--tt-primary)] hover:underline inline-flex items-center gap-1">
                      {m.source.title} <ExternalLink className="w-3 h-3" />
                    </a>
                    <p className="text-[var(--tt-muted)]">&ldquo;{m.excerpt}&rdquo;</p>
                  </div>
                ))
              )}
            </div>
          </div>

          {/* Follow-up Question Section */}
          <div className="pt-3 border-t border-[var(--tt-border)] space-y-3">
            <h3 className="text-xs font-bold uppercase tracking-wider text-[var(--tt-muted)]">
              Ask a Follow-up Question
            </h3>
            <form
              onSubmit={(e) => {
                e.preventDefault();
                if (followupQ.trim().length < 3) return;
                followupMut.mutate({ claimId: primaryClaim.id, question: followupQ.trim() });
              }}
              className="flex gap-2"
            >
              <input
                type="text"
                value={followupQ}
                onChange={(e) => setFollowupQ(e.target.value)}
                placeholder="Ask about evidence dates, missing context, or source credibility..."
                className="tt-input flex-1 px-3 py-2 text-sm"
              />
              <button type="submit" disabled={followupMut.isPending} className="tt-btn-secondary px-4 py-2 text-sm inline-flex items-center gap-1.5">
                <MessageSquare className="w-4 h-4" /> Ask
              </button>
            </form>

            {qaHistory.map((item, i) => (
              <div key={i} className="p-3 rounded bg-[var(--tt-surface-muted)] text-xs space-y-1">
                <p className="font-semibold">Q: {item.question}</p>
                <p className="leading-relaxed">{item.answer}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
