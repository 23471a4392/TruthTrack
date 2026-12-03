import { useRef, useState } from "react";
import { Link } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ArrowUpDown, Download, Search, Trash2 } from "lucide-react";
import { apiRequest, downloadReportFile } from "../api/client";
import { ConfirmDialog } from "../components/ConfirmDialog";
import { EmptyState, ErrorBanner, SkeletonRows } from "../components/StateBlocks";
import { VerdictBadge } from "../components/VerdictBadge";
import { useSearchShortcut } from "../hooks/useSearchShortcut";
import { useToast } from "../hooks/useToast";
import { CLAIM_CATEGORIES, VERDICT_OPTIONS, type HistoryItem } from "../types";

interface HistoryResponse {
  total: number;
  page: number;
  page_size: number;
  items: HistoryItem[];
}

export function HistoryPage() {
  const { notify } = useToast();
  const qc = useQueryClient();
  const searchInputRef = useRef<HTMLInputElement>(null);
  useSearchShortcut(searchInputRef);

  const [q, setQ] = useState("");
  const [category, setCategory] = useState("All");
  const [verdict, setVerdict] = useState("All");
  const [dateFrom, setDateFrom] = useState("");
  const [dateTo, setDateTo] = useState("");
  const [sort, setSort] = useState<"latest" | "oldest">("latest");
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [deleteTarget, setDeleteTarget] = useState<HistoryItem | null>(null);
  const [confirmBulk, setConfirmBulk] = useState(false);

  const params = new URLSearchParams();
  if (q.trim()) params.set("q", q.trim());
  if (category !== "All") params.set("category", category);
  if (verdict !== "All") params.set("verdict", verdict);
  if (dateFrom) params.set("date_from", dateFrom);
  if (dateTo) params.set("date_to", dateTo);
  params.set("sort", sort);

  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ["history", q, category, verdict, dateFrom, dateTo, sort],
    queryFn: () => apiRequest<HistoryResponse>(`/history?${params.toString()}`),
  });

  const deleteOneMut = useMutation({
    mutationFn: (id: string) => apiRequest(`/history/${id}`, { method: "DELETE" }),
    onSuccess: () => {
      setDeleteTarget(null);
      setSelectedIds([]);
      void qc.invalidateQueries({ queryKey: ["history"] });
      void qc.invalidateQueries({ queryKey: ["dashboard"] });
      notify("info", "Analysis report deleted from history.");
    },
    onError: (err: Error) => notify("error", err.message),
  });

  const bulkDeleteMut = useMutation({
    mutationFn: (ids: string[]) =>
      apiRequest<{ deleted_count: number }>("/history/bulk-delete", {
        method: "POST",
        body: JSON.stringify({ ids }),
      }),
    onSuccess: (res) => {
      setConfirmBulk(false);
      setSelectedIds([]);
      void qc.invalidateQueries({ queryKey: ["history"] });
      void qc.invalidateQueries({ queryKey: ["dashboard"] });
      notify("info", `Deleted ${res.deleted_count} analysis report(s).`);
    },
    onError: (err: Error) => notify("error", err.message),
  });

  const items = data?.items || [];
  const allSelected = items.length > 0 && selectedIds.length === items.length;

  const toggleSelectAll = () => {
    setSelectedIds(allSelected ? [] : items.map((i) => i.id));
  };

  const toggleRow = (id: string) => {
    setSelectedIds((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]));
  };

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <p className="text-xs uppercase tracking-widest font-semibold text-[var(--tt-secondary)]">Private Archive</p>
          <h1 className="font-editorial text-2xl sm:text-3xl font-bold mt-0.5">Analysis History</h1>
        </div>
        {selectedIds.length > 0 && (
          <button
            type="button"
            onClick={() => setConfirmBulk(true)}
            className="px-3.5 py-2 rounded text-xs font-semibold bg-[var(--tt-danger)] text-white inline-flex items-center gap-1.5"
          >
            <Trash2 className="w-3.5 h-3.5" /> Delete Selected ({selectedIds.length})
          </button>
        )}
      </div>

      {/* Filters */}
      <div className="tt-card p-4 grid sm:grid-cols-2 lg:grid-cols-6 gap-3">
        <div className="lg:col-span-2 relative">
          <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-[var(--tt-muted)]" />
          <input
            ref={searchInputRef}
            type="text"
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder="Search by article title (press / to focus)..."
            aria-label="Search history by title"
            className="tt-input w-full pl-9 pr-3 py-2 text-xs"
          />
        </div>
        <select
          aria-label="Filter by category"
          value={category}
          onChange={(e) => setCategory(e.target.value)}
          className="tt-input px-2.5 py-2 text-xs"
        >
          <option value="All">All Categories</option>
          {CLAIM_CATEGORIES.map((c) => (
            <option key={c} value={c}>{c}</option>
          ))}
        </select>
        <select
          aria-label="Filter by verdict"
          value={verdict}
          onChange={(e) => setVerdict(e.target.value)}
          className="tt-input px-2.5 py-2 text-xs"
        >
          <option value="All">All Verdicts</option>
          {VERDICT_OPTIONS.map((v) => (
            <option key={v} value={v}>{v}</option>
          ))}
        </select>
        <input
          type="date"
          aria-label="From date"
          value={dateFrom}
          onChange={(e) => setDateFrom(e.target.value)}
          className="tt-input px-2.5 py-2 text-xs"
        />
        <div className="flex gap-2">
          <input
            type="date"
            aria-label="To date"
            value={dateTo}
            onChange={(e) => setDateTo(e.target.value)}
            className="tt-input flex-1 px-2.5 py-2 text-xs min-w-0"
          />
          <button
            type="button"
            onClick={() => setSort((s) => (s === "latest" ? "oldest" : "latest"))}
            title={`Sorted by ${sort}`}
            className="tt-btn-secondary px-2.5 py-2 text-xs inline-flex items-center gap-1 shrink-0"
          >
            <ArrowUpDown className="w-3.5 h-3.5" /> {sort === "latest" ? "New" : "Old"}
          </button>
        </div>
      </div>

      {isLoading ? (
        <SkeletonRows count={4} />
      ) : error ? (
        <ErrorBanner message={(error as Error).message} onRetry={() => void refetch()} />
      ) : items.length === 0 ? (
        <EmptyState
          title="No Saved Reports Found"
          description="Try clearing your search filters or analyze a new article to store reports in your private history."
          action={
            <Link to="/analyze" className="tt-btn-primary px-4 py-2 text-xs inline-block">
              Analyze Article
            </Link>
          }
        />
      ) : (
        <div className="tt-card overflow-x-auto">
          <table className="w-full text-left border-collapse text-sm">
            <thead>
              <tr className="border-b border-[var(--tt-border)] bg-[var(--tt-surface-muted)]/60 text-xs uppercase tracking-wider text-[var(--tt-muted)]">
                <th className="p-3 w-10">
                  <input
                    type="checkbox"
                    aria-label="Select all history rows"
                    checked={allSelected}
                    onChange={toggleSelectAll}
                  />
                </th>
                <th className="p-3">Article / Claim Title</th>
                <th className="p-3">Category</th>
                <th className="p-3">Overall Verdict</th>
                <th className="p-3">Claims</th>
                <th className="p-3">Transparency</th>
                <th className="p-3">Date</th>
                <th className="p-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[var(--tt-border)]">
              {items.map((item) => (
                <tr key={item.id} className="hover:bg-[var(--tt-surface-muted)]/30">
                  <td className="p-3">
                    <input
                      type="checkbox"
                      aria-label={`Select ${item.title_snapshot}`}
                      checked={selectedIds.includes(item.id)}
                      onChange={() => toggleRow(item.id)}
                    />
                  </td>
                  <td className="p-3 max-w-xs">
                    <Link to={`/reports/${item.article_id}`} className="font-semibold hover:text-[var(--tt-primary)] line-clamp-1">
                      {item.title_snapshot}
                    </Link>
                  </td>
                  <td className="p-3 text-xs text-[var(--tt-muted)]">{item.category_snapshot}</td>
                  <td className="p-3">
                    <VerdictBadge verdict={item.overall_verdict} />
                  </td>
                  <td className="p-3 text-xs font-mono-code">
                    {item.claims_count} ({item.verified_true_count}T / {item.false_or_misleading_count}F)
                  </td>
                  <td className="p-3 text-xs font-mono-code">{item.credibility_score.toFixed(0)}/100</td>
                  <td className="p-3 text-xs text-[var(--tt-muted)] whitespace-nowrap">
                    {new Date(item.created_at).toLocaleDateString()}
                  </td>
                  <td className="p-3 text-right whitespace-nowrap space-x-1">
                    <button
                      type="button"
                      title="Download PDF"
                      onClick={() => void downloadReportFile(`/articles/${item.article_id}/report/pdf`, "report.pdf")}
                      className="p-1.5 rounded hover:bg-[var(--tt-surface-muted)] text-[var(--tt-muted)]"
                    >
                      <Download className="w-3.5 h-3.5" />
                    </button>
                    <button
                      type="button"
                      title="Delete report"
                      onClick={() => setDeleteTarget(item)}
                      className="p-1.5 rounded hover:bg-[var(--tt-danger-soft)] text-[var(--tt-danger)]"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <ConfirmDialog
        open={Boolean(deleteTarget)}
        title="Delete Analysis Report"
        description={`Permanently delete "${deleteTarget?.title_snapshot}" from your private history?`}
        busy={deleteOneMut.isPending}
        onCancel={() => setDeleteTarget(null)}
        onConfirm={() => deleteTarget && deleteOneMut.mutate(deleteTarget.id)}
      />

      <ConfirmDialog
        open={confirmBulk}
        title="Bulk Delete Reports"
        description={`Permanently delete ${selectedIds.length} selected report(s) from your history? This cannot be undone.`}
        busy={bulkDeleteMut.isPending}
        onCancel={() => setConfirmBulk(false)}
        onConfirm={() => bulkDeleteMut.mutate(selectedIds)}
      />
    </div>
  );
}
