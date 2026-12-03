import { useRef, useState } from "react";
import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { Compass, Flame, Search, ShieldAlert, ShieldCheck } from "lucide-react";
import { apiRequest } from "../api/client";
import { EmptyState, ErrorBanner, SkeletonRows } from "../components/StateBlocks";
import { VerdictBadge } from "../components/VerdictBadge";
import { useSearchShortcut } from "../hooks/useSearchShortcut";
import { CLAIM_CATEGORIES, VERDICT_OPTIONS, type ExplorerResponse } from "../types";

export function ExplorerPage() {
  const searchInputRef = useRef<HTMLInputElement>(null);
  useSearchShortcut(searchInputRef);
  const [q, setQ] = useState("");
  const [category, setCategory] = useState("All");
  const [verdict, setVerdict] = useState("All");

  const params = new URLSearchParams();
  if (q.trim()) params.set("q", q.trim());
  if (category !== "All") params.set("category", category);
  if (verdict !== "All") params.set("verdict", verdict);

  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ["explorer", q, category, verdict],
    queryFn: () => apiRequest<ExplorerResponse>(`/explorer?${params.toString()}`),
  });

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <p className="text-xs uppercase tracking-widest font-semibold text-[var(--tt-secondary)]">Public Verification Index</p>
          <h1 className="font-editorial text-2xl sm:text-3xl font-bold mt-0.5">News Explorer</h1>
          <p className="text-sm text-[var(--tt-muted)] mt-1">
            Browse verified dossiers, disputed claims, and category trends from the platform corpus.
          </p>
        </div>
        {data && !data.news_provider_configured && (
          <div className="px-3 py-1.5 rounded border border-[var(--tt-secondary)]/40 bg-[var(--tt-secondary-soft)] text-[var(--tt-secondary)] text-xs font-medium">
            Showing labeled Sample Corpus (set NEWS_API_KEY in backend .env for live news feeds)
          </div>
        )}
      </div>

      {/* Search & Filters */}
      <div className="tt-card p-4 grid sm:grid-cols-3 gap-3">
        <div className="relative">
          <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-[var(--tt-muted)]" />
          <input
            ref={searchInputRef}
            type="text"
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder="Search articles or claims (press / to focus)..."
            aria-label="Search news explorer"
            className="tt-input w-full pl-9 pr-3 py-2 text-sm"
          />
        </div>
        <select
          aria-label="Filter explorer by category"
          value={category}
          onChange={(e) => setCategory(e.target.value)}
          className="tt-input px-3 py-2 text-sm"
        >
          <option value="All">All Categories</option>
          {CLAIM_CATEGORIES.map((c) => (
            <option key={c} value={c}>{c}</option>
          ))}
        </select>
        <select
          aria-label="Filter explorer by verdict"
          value={verdict}
          onChange={(e) => setVerdict(e.target.value)}
          className="tt-input px-3 py-2 text-sm"
        >
          <option value="All">All Verdicts</option>
          {VERDICT_OPTIONS.map((v) => (
            <option key={v} value={v}>{v}</option>
          ))}
        </select>
      </div>

      {isLoading ? (
        <SkeletonRows count={4} />
      ) : error ? (
        <ErrorBanner message={(error as Error).message} onRetry={() => void refetch()} />
      ) : !data ? null : (
        <div className="grid lg:grid-cols-12 gap-6">
          <div className="lg:col-span-8 space-y-5">
            {/* Trending Topics */}
            {data.trending_topics.length > 0 && (
              <div className="flex flex-wrap items-center gap-2">
                <span className="text-xs font-semibold uppercase tracking-wider text-[var(--tt-muted)] inline-flex items-center gap-1 mr-1">
                  <Flame className="w-3.5 h-3.5 text-[var(--tt-accent)]" /> Trending Topics:
                </span>
                {data.trending_topics.map((t) => (
                  <button
                    key={t.topic}
                    type="button"
                    onClick={() => setCategory(t.topic === category ? "All" : t.topic)}
                    className={`px-2.5 py-1 rounded text-xs font-medium border ${
                      category === t.topic
                        ? "bg-[var(--tt-primary)] text-[#FFFCF6] border-[var(--tt-primary)]"
                        : "bg-[var(--tt-surface)] border-[var(--tt-border)] hover:bg-[var(--tt-surface-muted)]"
                    }`}
                  >
                    {t.topic} ({t.claims_count})
                  </button>
                ))}
              </div>
            )}

            {/* Reports List */}
            <div className="space-y-3">
              <h2 className="font-editorial text-xl font-bold flex items-center gap-2">
                <Compass className="w-5 h-5 text-[var(--tt-primary)]" /> Fact-Check Reports ({data.articles.length})
              </h2>
              {data.articles.length === 0 ? (
                <EmptyState
                  title="No Matching Dossiers"
                  description="Adjust your search keyword, category, or verdict filter."
                />
              ) : (
                data.articles.map((art) => (
                  <Link
                    key={art.id}
                    to={`/reports/${art.id}`}
                    className="tt-card p-4 block hover:border-[var(--tt-primary)] transition-colors space-y-1.5"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="text-xs font-semibold uppercase tracking-wider text-[var(--tt-secondary)]">
                        {art.primary_category} • {art.claims_count} claims • Sample Data
                      </span>
                      <VerdictBadge verdict={art.overall_verdict} />
                    </div>
                    <h3 className="font-editorial text-lg font-semibold">{art.title}</h3>
                    <p className="text-xs text-[var(--tt-muted)] leading-relaxed">{art.summary}</p>
                  </Link>
                ))
              )}
            </div>
          </div>

          <div className="lg:col-span-4 space-y-5">
            {/* Most Disputed */}
            <div className="tt-card p-4 space-y-3">
              <h2 className="font-editorial text-lg font-bold flex items-center gap-1.5 text-[var(--tt-danger)]">
                <ShieldAlert className="w-4 h-4" /> Disputed &amp; False Claims
              </h2>
              {data.disputed_claims.length === 0 ? (
                <p className="text-xs text-[var(--tt-muted)]">No disputed claims match the active filters.</p>
              ) : (
                <div className="space-y-2.5">
                  {data.disputed_claims.map((c) => (
                    <Link
                      key={c.id}
                      to={`/reports/${c.article_id}`}
                      className="block p-3 rounded bg-[var(--tt-bg)] border border-[var(--tt-border)] hover:border-[var(--tt-danger)] space-y-1.5"
                    >
                      <VerdictBadge verdict={c.verification_result?.verdict} />
                      <p className="text-xs font-medium leading-snug">{c.simplified_claim}</p>
                    </Link>
                  ))}
                </div>
              )}
            </div>

            {/* Recently Verified */}
            <div className="tt-card p-4 space-y-3">
              <h2 className="font-editorial text-lg font-bold flex items-center gap-1.5 text-[var(--tt-primary)]">
                <ShieldCheck className="w-4 h-4" /> Recently Fact-Checked
              </h2>
              {data.recently_verified_claims.length === 0 ? (
                <p className="text-xs text-[var(--tt-muted)]">No verified claims match the active filters.</p>
              ) : (
                <div className="space-y-2.5">
                  {data.recently_verified_claims.map((c) => (
                    <Link
                      key={c.id}
                      to={`/reports/${c.article_id}`}
                      className="block p-3 rounded bg-[var(--tt-bg)] border border-[var(--tt-border)] hover:border-[var(--tt-primary)] space-y-1.5"
                    >
                      <VerdictBadge verdict={c.verification_result?.verdict} />
                      <p className="text-xs font-medium leading-snug">{c.simplified_claim}</p>
                    </Link>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
