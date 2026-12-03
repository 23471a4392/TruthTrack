import { useState } from "react";
import { useParams } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  AlertTriangle,
  Calendar,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Download,
  ExternalLink,
  FileJson,
  MessageSquare,
  Pencil,
  Plus,
  Printer,
  RefreshCw,
  ShieldCheck,
  Trash2,
  XCircle,
} from "lucide-react";
import { apiRequest, downloadReportFile } from "../api/client";
import { ConfirmDialog } from "../components/ConfirmDialog";
import { EmptyState, ErrorBanner, SkeletonRows } from "../components/StateBlocks";
import { ImportanceBadge, VerdictBadge } from "../components/VerdictBadge";
import { useToast } from "../hooks/useToast";
import {
  CLAIM_CATEGORIES,
  VERDICT_OPTIONS,
  type ArticleDetail,
  type Claim,
  type FollowupAnswer,
} from "../types";

export function ReportDetailPage() {
  const { id } = useParams<{ id: string }>();
  const { notify } = useToast();
  const qc = useQueryClient();

  const [verdictFilter, setVerdictFilter] = useState("All");
  const [catFilter, setCatFilter] = useState("All");
  const [showRawText, setShowRawText] = useState(false);

  // Manual claim creation & editing
  const [showAddClaim, setShowAddClaim] = useState(false);
  const [newClaimText, setNewClaimText] = useState("");
  const [newClaimCat, setNewClaimCat] = useState<string>("Politics");
  const [newClaimImp, setNewClaimImp] = useState<"high" | "medium" | "low">("medium");

  const [editingClaimId, setEditingClaimId] = useState<string | null>(null);
  const [editText, setEditText] = useState("");
  const [editCat, setEditCat] = useState("Politics");
  const [editImp, setEditImp] = useState<"high" | "medium" | "low">("medium");

  const [claimToDelete, setClaimToDelete] = useState<Claim | null>(null);

  // Followup Q&A per claim
  const [followupInputs, setFollowupInputs] = useState<Record<string, string>>({});
  const [followupAnswers, setFollowupAnswers] = useState<Record<string, FollowupAnswer[]>>({});

  const { data: article, isLoading, error, refetch } = useQuery({
    queryKey: ["article", id],
    queryFn: () => apiRequest<ArticleDetail>(`/articles/${id}`),
    enabled: Boolean(id),
  });

  const verifyAllMut = useMutation({
    mutationFn: () => apiRequest<ArticleDetail>(`/articles/${id}/verify`, { method: "POST" }),
    onSuccess: (updated) => {
      qc.setQueryData(["article", id], updated);
      notify("success", "Verification completed across all claims.");
    },
    onError: (err: Error) => notify("error", err.message),
  });

  const addClaimMut = useMutation({
    mutationFn: () =>
      apiRequest(`/articles/${id}/claims`, {
        method: "POST",
        body: JSON.stringify({
          original_text: newClaimText,
          category: newClaimCat,
          importance: newClaimImp,
        }),
      }),
    onSuccess: () => {
      setNewClaimText("");
      setShowAddClaim(false);
      void qc.invalidateQueries({ queryKey: ["article", id] });
      notify("success", "Claim added. Click 'Verify All Claims' to check evidence.");
    },
    onError: (err: Error) => notify("error", err.message),
  });

  const updateClaimMut = useMutation({
    mutationFn: (claimId: string) =>
      apiRequest(`/articles/${id}/claims/${claimId}`, {
        method: "PUT",
        body: JSON.stringify({
          original_text: editText,
          simplified_claim: editText,
          category: editCat,
          importance: editImp,
        }),
      }),
    onSuccess: () => {
      setEditingClaimId(null);
      void qc.invalidateQueries({ queryKey: ["article", id] });
      notify("success", "Claim updated. Re-verify to refresh evidence.");
    },
    onError: (err: Error) => notify("error", err.message),
  });

  const deleteClaimMut = useMutation({
    mutationFn: (claimId: string) =>
      apiRequest(`/articles/${id}/claims/${claimId}`, {
        method: "DELETE",
      }),
    onSuccess: () => {
      setClaimToDelete(null);
      void qc.invalidateQueries({ queryKey: ["article", id] });
      notify("info", "Claim removed from analysis.");
    },
    onError: (err: Error) => notify("error", err.message),
  });

  const followupMut = useMutation({
    mutationFn: ({ claimId, question }: { claimId: string; question: string }) =>
      apiRequest<FollowupAnswer>(`/claims/${claimId}/followup`, {
        method: "POST",
        body: JSON.stringify({ question }),
      }),
    onSuccess: (ans) => {
      setFollowupAnswers((prev) => ({
        ...prev,
        [ans.claim_id]: [...(prev[ans.claim_id] || []), ans],
      }));
      setFollowupInputs((prev) => ({ ...prev, [ans.claim_id]: "" }));
    },
    onError: (err: Error) => notify("error", err.message),
  });

  const handleDownloadPdf = async () => {
    if (!article) return;
    try {
      await downloadReportFile(`/articles/${article.id}/report/pdf`, `truthtrack-report.pdf`);
      notify("success", "PDF report downloaded.");
    } catch (err) {
      notify("error", err instanceof Error ? err.message : "PDF export failed.");
    }
  };

  const handleDownloadJson = async () => {
    if (!article) return;
    try {
      await downloadReportFile(`/articles/${article.id}/report/json`, `truthtrack-report.json`);
      notify("success", "JSON report downloaded.");
    } catch (err) {
      notify("error", err instanceof Error ? err.message : "JSON export failed.");
    }
  };

  const handleDownloadCsv = async () => {
    if (!article) return;
    try {
      await downloadReportFile(`/articles/${article.id}/report/csv`, `truthtrack-report.csv`);
      notify("success", "CSV claims matrix downloaded.");
    } catch (err) {
      notify("error", err instanceof Error ? err.message : "CSV export failed.");
    }
  };

  if (isLoading) return <SkeletonRows count={4} />;
  if (error) return <ErrorBanner message={(error as Error).message} onRetry={() => void refetch()} />;
  if (!article) return <EmptyState title="Report Not Found" description="The requested verification report does not exist." />;

  const filteredClaims = article.claims.filter((c) => {
    const v = c.verification_result?.verdict || "UNVERIFIED";
    const okV = verdictFilter === "All" || v === verdictFilter;
    const okC = catFilter === "All" || c.category === catFilter;
    return okV && okC;
  });

  const cred = article.credibility;

  return (
    <div className="space-y-6">
      {/* Header & Actions */}
      <div className="tt-card p-5 sm:p-6 space-y-4">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div className="space-y-1.5 flex-1 min-w-0">
            <div className="flex flex-wrap items-center gap-2 text-xs">
              <span className="font-mono-code uppercase font-semibold text-[var(--tt-secondary)]">
                {article.primary_category}
              </span>
              <span className="text-[var(--tt-muted)]">•</span>
              <span className="text-[var(--tt-muted)]">{article.domain || article.input_type}</span>
              {article.published_at && (
                <>
                  <span className="text-[var(--tt-muted)]">•</span>
                  <span className="inline-flex items-center gap-1 text-[var(--tt-muted)]">
                    <Calendar className="w-3 h-3" /> {article.published_at}
                  </span>
                </>
              )}
              {article.is_demo_data && (
                <span className="px-2 py-0.5 rounded bg-[var(--tt-secondary-soft)] text-[var(--tt-secondary)] font-semibold">
                  Sample Dataset
                </span>
              )}
            </div>
            <h1 className="font-editorial text-2xl sm:text-3xl font-bold leading-tight">{article.title}</h1>
            <p className="text-xs text-[var(--tt-muted)]">
              {article.author ? `By ${article.author} • ` : ""}
              {article.word_count} words • Language: {article.language.toUpperCase()} • Analyzed{" "}
              {new Date(article.created_at).toLocaleString()}
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2 shrink-0 no-print">
            <VerdictBadge verdict={article.overall_verdict} size="md" />
            <button
              type="button"
              onClick={() => verifyAllMut.mutate()}
              disabled={verifyAllMut.isPending}
              className="tt-btn-primary px-3 py-1.5 text-xs inline-flex items-center gap-1.5"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${verifyAllMut.isPending ? "animate-spin" : ""}`} />
              {verifyAllMut.isPending ? "Verifying..." : "Verify All Claims"}
            </button>
            <button type="button" onClick={() => void handleDownloadPdf()} className="tt-btn-secondary px-3 py-1.5 text-xs inline-flex items-center gap-1.5">
              <Download className="w-3.5 h-3.5" /> PDF
            </button>
            <button type="button" onClick={() => void handleDownloadJson()} className="tt-btn-secondary px-3 py-1.5 text-xs inline-flex items-center gap-1.5">
              <FileJson className="w-3.5 h-3.5" /> JSON
            </button>
            <button type="button" onClick={() => void handleDownloadCsv()} className="tt-btn-secondary px-3 py-1.5 text-xs inline-flex items-center gap-1.5">
              <Download className="w-3.5 h-3.5" /> CSV
            </button>
            <button type="button" onClick={() => window.print()} className="tt-btn-secondary px-3 py-1.5 text-xs inline-flex items-center gap-1.5">
              <Printer className="w-3.5 h-3.5" /> Print
            </button>
          </div>
        </div>

        {article.summary && (
          <p className="text-sm text-[var(--tt-muted)] leading-relaxed border-t border-[var(--tt-border)] pt-3">
            {article.summary}
          </p>
        )}

        {article.source_url && (
          <a
            href={article.source_url}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1.5 text-xs text-[var(--tt-primary)] hover:underline break-all"
          >
            Original Article Source <ExternalLink className="w-3 h-3 shrink-0" />
          </a>
        )}
      </div>

      {/* Module G: Separate Article Credibility & Transparency Assessment */}
      {cred && (
        <section className="tt-card p-5 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[var(--tt-border)] pb-3">
            <div>
              <p className="text-xs uppercase tracking-widest font-semibold text-[var(--tt-secondary)]">
                Article Quality &amp; Transparency (Distinct from Claim Truthfulness)
              </p>
              <h2 className="font-editorial text-xl font-bold mt-0.5">
                Editorial Credibility Assessment — {cred.rating_label} ({cred.overall_score.toFixed(1)}/100)
              </h2>
            </div>
            <div className="w-36 h-2.5 rounded-full bg-[var(--tt-surface-muted)] overflow-hidden">
              <div
                className="h-full bg-[var(--tt-primary)]"
                style={{ width: `${Math.min(100, Math.max(0, cred.overall_score))}%` }}
              />
            </div>
          </div>

          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-3">
            {cred.indicators.map((ind) => (
              <div key={ind.key} className="p-3 rounded border border-[var(--tt-border)] bg-[var(--tt-bg)] space-y-1">
                <div className="flex items-center justify-between gap-2">
                  <span className="text-xs font-semibold">{ind.label}</span>
                  <span
                    className={`text-[10px] font-mono-code uppercase px-1.5 py-0.5 rounded ${
                      ind.status === "good"
                        ? "bg-[var(--tt-primary-soft)] text-[var(--tt-primary)]"
                        : ind.status === "warn"
                          ? "bg-[var(--tt-secondary-soft)] text-[var(--tt-secondary)]"
                          : "bg-[var(--tt-accent-soft)] text-[var(--tt-accent)]"
                    }`}
                  >
                    {ind.status}
                  </span>
                </div>
                <p className="text-xs text-[var(--tt-muted)] leading-snug">{ind.detail}</p>
              </div>
            ))}
          </div>

          <p className="text-xs text-[var(--tt-muted)] italic">{cred.assessment_summary}</p>
        </section>
      )}

      {/* Claims Toolbar + Manual Add */}
      <div className="flex flex-wrap items-center justify-between gap-3 no-print">
        <div className="flex flex-wrap items-center gap-2">
          <h2 className="font-editorial text-xl font-bold mr-2">
            Extracted Claims ({filteredClaims.length} / {article.claims.length})
          </h2>
          <select
            aria-label="Filter claims by verdict"
            value={verdictFilter}
            onChange={(e) => setVerdictFilter(e.target.value)}
            className="tt-input px-2.5 py-1.5 text-xs"
          >
            <option value="All">All Verdicts</option>
            {VERDICT_OPTIONS.map((v) => (
              <option key={v} value={v}>
                {v}
              </option>
            ))}
          </select>
          <select
            aria-label="Filter claims by category"
            value={catFilter}
            onChange={(e) => setCatFilter(e.target.value)}
            className="tt-input px-2.5 py-1.5 text-xs"
          >
            <option value="All">All Categories</option>
            {CLAIM_CATEGORIES.map((c) => (
              <option key={c} value={c}>
                {c}
              </option>
            ))}
          </select>
        </div>

        <button
          type="button"
          onClick={() => setShowAddClaim((s) => !s)}
          className="tt-btn-secondary px-3 py-1.5 text-xs inline-flex items-center gap-1.5"
        >
          <Plus className="w-3.5 h-3.5" /> Add Claim Manually
        </button>
      </div>

      {showAddClaim && (
        <div className="tt-card p-4 space-y-3 no-print">
          <h3 className="font-editorial text-base font-semibold">Add Custom Claim for Verification</h3>
          <textarea
            rows={2}
            value={newClaimText}
            onChange={(e) => setNewClaimText(e.target.value)}
            placeholder="Enter a factual statement to append and verify..."
            className="tt-input w-full px-3 py-2 text-sm"
          />
          <div className="flex flex-wrap items-center gap-3">
            <select
              value={newClaimCat}
              onChange={(e) => setNewClaimCat(e.target.value)}
              className="tt-input px-2.5 py-1.5 text-xs"
            >
              {CLAIM_CATEGORIES.map((c) => (
                <option key={c} value={c}>
                  {c}
                </option>
              ))}
            </select>
            <select
              value={newClaimImp}
              onChange={(e) => setNewClaimImp(e.target.value as "high" | "medium" | "low")}
              className="tt-input px-2.5 py-1.5 text-xs"
            >
              <option value="high">High Priority</option>
              <option value="medium">Medium Priority</option>
              <option value="low">Low Priority</option>
            </select>
            <div className="ml-auto flex gap-2">
              <button type="button" onClick={() => setShowAddClaim(false)} className="tt-btn-secondary px-3 py-1.5 text-xs">
                Cancel
              </button>
              <button
                type="button"
                disabled={newClaimText.trim().length < 8 || addClaimMut.isPending}
                onClick={() => addClaimMut.mutate()}
                className="tt-btn-primary px-3.5 py-1.5 text-xs"
              >
                {addClaimMut.isPending ? "Saving..." : "Save Claim"}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Claims + Evidence Explorer */}
      {filteredClaims.length === 0 ? (
        <EmptyState
          title="No Claims Match Current Filters"
          description="Try clearing the verdict/category filters or add a claim manually to verify."
        />
      ) : (
        <div className="space-y-5">
          {filteredClaims.map((claim) => {
            const vr = claim.verification_result;
            const supporting = claim.evidence_matches.filter((m) => m.stance === "supporting");
            const contradicting = claim.evidence_matches.filter((m) => m.stance === "contradicting");
            const neutral = claim.evidence_matches.filter((m) => m.stance === "neutral");
            const isEditing = editingClaimId === claim.id;

            return (
              <article key={claim.id} className="tt-card p-5 space-y-4">
                {/* Claim Top Meta */}
                <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[var(--tt-border)] pb-3">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="font-mono-code text-xs font-bold px-2 py-0.5 rounded bg-[var(--tt-surface-muted)]">
                      {claim.claim_code}
                    </span>
                    <span className="text-xs font-semibold text-[var(--tt-secondary)]">{claim.category}</span>
                    <ImportanceBadge importance={claim.importance} />
                    {claim.has_statistics && (
                      <span className="text-[11px] font-mono-code px-2 py-0.5 rounded bg-[var(--tt-primary-soft)] text-[var(--tt-primary)]">
                        STATISTICAL
                      </span>
                    )}
                  </div>

                  <div className="flex items-center gap-2">
                    <VerdictBadge verdict={vr?.verdict || "UNVERIFIED"} size="md" />
                    <button
                      type="button"
                      onClick={() => {
                        setEditingClaimId(claim.id);
                        setEditText(claim.simplified_claim);
                        setEditCat(claim.category);
                        setEditImp(claim.importance);
                      }}
                      title="Edit claim"
                      className="p-1.5 rounded hover:bg-[var(--tt-surface-muted)] text-[var(--tt-muted)] no-print"
                    >
                      <Pencil className="w-3.5 h-3.5" />
                    </button>
                    <button
                      type="button"
                      onClick={() => setClaimToDelete(claim)}
                      title="Delete claim"
                      className="p-1.5 rounded hover:bg-[var(--tt-danger-soft)] text-[var(--tt-danger)] no-print"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>

                {/* Claim Statement or Edit Form */}
                {isEditing ? (
                  <div className="space-y-3 bg-[var(--tt-bg)] p-3.5 rounded border border-[var(--tt-border)] no-print">
                    <textarea
                      rows={2}
                      value={editText}
                      onChange={(e) => setEditText(e.target.value)}
                      className="tt-input w-full px-3 py-2 text-sm"
                    />
                    <div className="flex flex-wrap items-center gap-2">
                      <select value={editCat} onChange={(e) => setEditCat(e.target.value)} className="tt-input px-2.5 py-1.5 text-xs">
                        {CLAIM_CATEGORIES.map((c) => (
                          <option key={c} value={c}>{c}</option>
                        ))}
                      </select>
                      <select
                        value={editImp}
                        onChange={(e) => setEditImp(e.target.value as "high" | "medium" | "low")}
                        className="tt-input px-2.5 py-1.5 text-xs"
                      >
                        <option value="high">High</option>
                        <option value="medium">Medium</option>
                        <option value="low">Low</option>
                      </select>
                      <div className="ml-auto flex gap-2">
                        <button type="button" onClick={() => setEditingClaimId(null)} className="tt-btn-secondary px-3 py-1 text-xs">
                          Cancel
                        </button>
                        <button
                          type="button"
                          onClick={() => updateClaimMut.mutate(claim.id)}
                          disabled={updateClaimMut.isPending}
                          className="tt-btn-primary px-3 py-1 text-xs"
                        >
                          Save Changes
                        </button>
                      </div>
                    </div>
                  </div>
                ) : (
                  <div className="space-y-1.5">
                    <p className="font-editorial text-lg font-semibold leading-snug">{claim.simplified_claim}</p>
                    {claim.original_text !== claim.simplified_claim && (
                      <p className="text-xs text-[var(--tt-muted)]">Original excerpt: &ldquo;{claim.original_text}&rdquo;</p>
                    )}
                    {claim.entities.length > 0 && (
                      <div className="flex flex-wrap gap-1.5 pt-1">
                        {claim.entities.map((ent) => (
                          <span
                            key={ent.id}
                            className="text-[11px] font-mono-code px-2 py-0.5 rounded border border-[var(--tt-border)] bg-[var(--tt-bg)]"
                          >
                            {ent.entity_type}: {ent.entity_text}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>
                )}

                {/* Verification Explanation */}
                {vr && (
                  <div className="p-3.5 rounded bg-[var(--tt-bg)] border border-[var(--tt-border)] space-y-2 text-sm">
                    <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                      <span className="font-semibold text-[var(--tt-primary)] inline-flex items-center gap-1">
                        <ShieldCheck className="w-3.5 h-3.5" />
                        Confidence: {vr.confidence_level.toUpperCase()} ({Math.round(vr.confidence_score * 100)}%)
                      </span>
                      <span className="text-[var(--tt-muted)]">Note: Confidence measures source coverage, not guaranteed truth.</span>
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

                {/* Module F: Evidence Explorer (Supporting vs Contradicting) */}
                <div className="space-y-2.5">
                  <h3 className="text-xs uppercase tracking-widest font-bold text-[var(--tt-muted)]">
                    Evidence Explorer
                  </h3>
                  {claim.evidence_matches.length === 0 ? (
                    <div className="p-3.5 rounded border border-dashed border-[var(--tt-border)] text-xs text-[var(--tt-muted)]">
                      Insufficient evidence available. No primary or independent fact-check sources matched this claim.
                    </div>
                  ) : (
                    <div className="grid md:grid-cols-2 gap-3">
                      {/* Supporting Column */}
                      <div className="p-3.5 rounded border border-[var(--tt-primary)]/25 bg-[var(--tt-primary-soft)]/25 space-y-2.5">
                        <div className="flex items-center justify-between text-xs font-bold text-[var(--tt-primary)] uppercase tracking-wider">
                          <span className="inline-flex items-center gap-1.5">
                            <CheckCircle2 className="w-3.5 h-3.5" /> Supporting Evidence ({supporting.length})
                          </span>
                        </div>
                        {supporting.length === 0 ? (
                          <p className="text-xs text-[var(--tt-muted)]">No supporting sources matched.</p>
                        ) : (
                          supporting.map((m) => <EvidenceCard key={m.id} match={m} />)
                        )}
                      </div>

                      {/* Contradicting Column */}
                      <div className="p-3.5 rounded border border-[var(--tt-danger)]/25 bg-[var(--tt-danger-soft)]/25 space-y-2.5">
                        <div className="flex items-center justify-between text-xs font-bold text-[var(--tt-danger)] uppercase tracking-wider">
                          <span className="inline-flex items-center gap-1.5">
                            <XCircle className="w-3.5 h-3.5" /> Contradicting Evidence ({contradicting.length})
                          </span>
                        </div>
                        {contradicting.length === 0 ? (
                          <p className="text-xs text-[var(--tt-muted)]">No contradicting sources matched.</p>
                        ) : (
                          contradicting.map((m) => <EvidenceCard key={m.id} match={m} />)
                        )}
                      </div>
                    </div>
                  )}

                  {neutral.length > 0 && (
                    <div className="p-3 rounded border border-[var(--tt-border)] bg-[var(--tt-bg)] space-y-2">
                      <p className="text-xs font-semibold text-[var(--tt-muted)] uppercase tracking-wider">
                        Related Context Sources ({neutral.length})
                      </p>
                      <div className="grid md:grid-cols-2 gap-2.5">
                        {neutral.map((m) => (
                          <EvidenceCard key={m.id} match={m} />
                        ))}
                      </div>
                    </div>
                  )}
                </div>

                {/* Follow-up Question */}
                <div className="pt-2 border-t border-[var(--tt-border)] space-y-2.5 no-print">
                  <form
                    onSubmit={(e) => {
                      e.preventDefault();
                      const q = (followupInputs[claim.id] || "").trim();
                      if (q.length < 3) return;
                      followupMut.mutate({ claimId: claim.id, question: q });
                    }}
                    className="flex gap-2"
                  >
                    <input
                      type="text"
                      value={followupInputs[claim.id] || ""}
                      onChange={(e) => setFollowupInputs((p) => ({ ...p, [claim.id]: e.target.value }))}
                      placeholder="Ask a follow-up question about this claim's sources or context..."
                      className="tt-input flex-1 px-3 py-1.5 text-xs"
                    />
                    <button
                      type="submit"
                      disabled={followupMut.isPending}
                      className="tt-btn-secondary px-3 py-1.5 text-xs inline-flex items-center gap-1.5"
                    >
                      <MessageSquare className="w-3.5 h-3.5" /> Ask
                    </button>
                  </form>

                  {(followupAnswers[claim.id] || []).map((item, idx) => (
                    <div key={idx} className="p-3 rounded bg-[var(--tt-surface-muted)] text-xs space-y-1">
                      <p className="font-semibold">Q: {item.question}</p>
                      <p className="text-[var(--tt-text)] leading-relaxed">{item.answer}</p>
                    </div>
                  ))}
                </div>
              </article>
            );
          })}
        </div>
      )}

      {/* Collapsible Extracted Text */}
      <div className="tt-card p-4">
        <button
          type="button"
          onClick={() => setShowRawText((s) => !s)}
          className="w-full flex items-center justify-between text-sm font-semibold"
        >
          <span>Extracted Clean Article Text ({article.extraction_method})</span>
          {showRawText ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
        </button>
        {showRawText && (
          <pre className="mt-3 pt-3 border-t border-[var(--tt-border)] text-xs text-[var(--tt-muted)] whitespace-pre-wrap font-sans leading-relaxed max-h-96 overflow-y-auto">
            {article.cleaned_text}
          </pre>
        )}
      </div>

      <ConfirmDialog
        open={Boolean(claimToDelete)}
        title="Delete Extracted Claim"
        description={`Remove "${claimToDelete?.simplified_claim}" from this verification report?`}
        busy={deleteClaimMut.isPending}
        onCancel={() => setClaimToDelete(null)}
        onConfirm={() => claimToDelete && deleteClaimMut.mutate(claimToDelete.id)}
      />
    </div>
  );
}

function EvidenceCard({ match }: { match: ArticleDetail["claims"][number]["evidence_matches"][number] }) {
  const src = match.source;
  return (
    <div className="p-3 rounded bg-[var(--tt-surface)] border border-[var(--tt-border)] space-y-1.5 text-xs">
      <div className="flex flex-wrap items-center justify-between gap-1.5">
        <span className="font-semibold text-[var(--tt-text)]">{src.publisher}</span>
        <div className="flex items-center gap-1.5">
          <span className="font-mono-code text-[10px] uppercase px-1.5 py-0.5 rounded bg-[var(--tt-surface-muted)]">
            {src.source_tier}
          </span>
          <span className="font-mono-code text-[10px] text-[var(--tt-muted)]">
            Rel: {Math.round(match.relevance_score * 100)}%
          </span>
        </div>
      </div>

      <a
        href={src.url}
        target="_blank"
        rel="noopener noreferrer"
        className="font-medium text-[var(--tt-primary)] hover:underline inline-flex items-center gap-1 leading-snug"
      >
        {src.title} <ExternalLink className="w-3 h-3 shrink-0" />
      </a>

      <p className="text-[var(--tt-muted)] leading-relaxed">&ldquo;{match.excerpt}&rdquo;</p>
      <p className="text-[11px] text-[var(--tt-text)]">
        <strong>Assessment:</strong> {match.rationale}
      </p>

      <div className="flex flex-wrap items-center justify-between gap-2 text-[10px] text-[var(--tt-muted)] pt-1">
        <span>Published: {src.published_at || "Undated"}</span>
        <span>Credibility: {Math.round(src.credibility_score * 100)}/100</span>
      </div>

      {!src.is_independent && (
        <div className="flex items-center gap-1 text-[10px] text-[var(--tt-accent)] font-semibold">
          <AlertTriangle className="w-3 h-3" /> {src.independence_note}
        </div>
      )}
    </div>
  );
}
