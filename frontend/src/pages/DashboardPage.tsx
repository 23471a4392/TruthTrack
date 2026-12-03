import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { AlertTriangle, CheckCircle2, FileSearch, FileText, HelpCircle, Plus, XCircle } from "lucide-react";
import { apiRequest } from "../api/client";
import { EmptyState, ErrorBanner, SkeletonRows } from "../components/StateBlocks";
import { VerdictBadge } from "../components/VerdictBadge";
import type { DashboardStats } from "../types";

const VERDICT_COLORS: Record<string, string> = {
  TRUE: "#1D4B3A",
  "MOSTLY TRUE": "#3D8B6D",
  "PARTIALLY TRUE": "#B18A48",
  MISLEADING: "#C65A35",
  "MOSTLY FALSE": "#B94A3E",
  FALSE: "#A63429",
  UNVERIFIED: "#7A7E78",
  "INSUFFICIENT EVIDENCE": "#9A9D96",
};

export function DashboardPage() {
  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ["dashboard"],
    queryFn: () => apiRequest<DashboardStats>("/dashboard"),
  });

  if (isLoading) return <SkeletonRows count={4} />;
  if (error) return <ErrorBanner message={(error as Error).message} onRetry={() => void refetch()} />;
  if (!data) return null;

  const kpis = [
    { label: "Articles Analyzed", value: data.total_articles, icon: FileText, color: "text-[var(--tt-text)]" },
    { label: "Claims Extracted", value: data.total_claims, icon: FileSearch, color: "text-[var(--tt-secondary)]" },
    { label: "Verified Claims", value: data.verified_claims, icon: CheckCircle2, color: "text-[var(--tt-primary)]" },
    { label: "False Claims", value: data.false_claims, icon: XCircle, color: "text-[var(--tt-danger)]" },
    { label: "Misleading / Partial", value: data.misleading_claims, icon: AlertTriangle, color: "text-[var(--tt-accent)]" },
    { label: "Unverified", value: data.unverified_claims, icon: HelpCircle, color: "text-[var(--tt-muted)]" },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <p className="text-xs uppercase tracking-widest font-semibold text-[var(--tt-secondary)]">Editorial Intelligence</p>
          <h1 className="font-editorial text-2xl sm:text-3xl font-bold mt-0.5">Verification Dashboard</h1>
        </div>
        <div className="flex gap-2">
          <Link to="/claim-checker" className="tt-btn-secondary px-3.5 py-2 text-xs font-semibold">
            Verify Single Claim
          </Link>
          <Link to="/analyze" className="tt-btn-primary px-3.5 py-2 text-xs inline-flex items-center gap-1.5">
            <Plus className="w-3.5 h-3.5" /> New Article Analysis
          </Link>
        </div>
      </div>

      {/* KPI Strip */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
        {kpis.map((k) => {
          const Icon = k.icon;
          return (
            <div key={k.label} className="tt-card p-3.5 space-y-1">
              <div className="flex items-center justify-between text-xs text-[var(--tt-muted)]">
                <span className="truncate">{k.label}</span>
                <Icon className={`w-3.5 h-3.5 shrink-0 ${k.color}`} />
              </div>
              <p className={`font-editorial text-2xl font-bold ${k.color}`}>{k.value}</p>
            </div>
          );
        })}
      </div>

      {/* Charts */}
      <div className="grid lg:grid-cols-3 gap-5">
        <div className="tt-card p-4 lg:col-span-2 space-y-3">
          <div>
            <h2 className="font-editorial text-lg font-semibold">Weekly Verification Activity</h2>
            <p className="text-xs text-[var(--tt-muted)]">Articles and claims analyzed over the past 7 days (live DB records)</p>
          </div>
          <div className="h-60">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={data.weekly_trends}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--tt-border)" />
                <XAxis dataKey="date" tick={{ fontSize: 11, fill: "var(--tt-muted)" }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: "var(--tt-muted)" }} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: "var(--tt-surface)",
                    borderColor: "var(--tt-border)",
                    fontSize: "12px",
                  }}
                />
                <Line type="monotone" dataKey="articles" name="Articles" stroke="#1D4B3A" strokeWidth={2} dot={{ r: 3 }} />
                <Line type="monotone" dataKey="claims" name="Claims" stroke="#B18A48" strokeWidth={2} dot={{ r: 3 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="tt-card p-4 space-y-3">
          <div>
            <h2 className="font-editorial text-lg font-semibold">Verdict Distribution</h2>
            <p className="text-xs text-[var(--tt-muted)]">Breakdown across all extracted claims</p>
          </div>
          {data.verdict_distribution.length === 0 ? (
            <div className="h-60 flex items-center justify-center text-xs text-[var(--tt-muted)]">
              Analyze an article to view verdict distribution.
            </div>
          ) : (
            <div className="h-60">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={data.verdict_distribution}
                    dataKey="count"
                    nameKey="verdict"
                    cx="50%"
                    cy="50%"
                    innerRadius={42}
                    outerRadius={76}
                    paddingAngle={2}
                  >
                    {data.verdict_distribution.map((entry) => (
                      <Cell key={entry.verdict} fill={VERDICT_COLORS[entry.verdict] || "#7A7E78"} />
                    ))}
                  </Pie>
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "var(--tt-surface)",
                      borderColor: "var(--tt-border)",
                      fontSize: "12px",
                    }}
                  />
                </PieChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>
      </div>

      {/* Category Breakdown & Recent Reports */}
      <div className="grid lg:grid-cols-12 gap-5">
        <div className="tt-card p-4 lg:col-span-5 space-y-3">
          <div>
            <h2 className="font-editorial text-lg font-semibold">Category Breakdown</h2>
            <p className="text-xs text-[var(--tt-muted)]">Claims checked per editorial beat</p>
          </div>
          {data.category_breakdown.length === 0 ? (
            <p className="text-xs text-[var(--tt-muted)] py-8 text-center">No categorized claims recorded yet.</p>
          ) : (
            <div className="h-60">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.category_breakdown} layout="vertical" margin={{ left: 20 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--tt-border)" />
                  <XAxis type="number" allowDecimals={false} tick={{ fontSize: 11, fill: "var(--tt-muted)" }} />
                  <YAxis dataKey="category" type="category" width={105} tick={{ fontSize: 11, fill: "var(--tt-text)" }} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "var(--tt-surface)",
                      borderColor: "var(--tt-border)",
                      fontSize: "12px",
                    }}
                  />
                  <Bar dataKey="count" name="Claims" fill="#1D4B3A" radius={[0, 3, 3, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>

        <div className="tt-card p-4 lg:col-span-7 space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="font-editorial text-lg font-semibold">Recent Analysis Reports</h2>
            <Link to="/history" className="text-xs font-semibold text-[var(--tt-primary)] hover:underline">
              View All History
            </Link>
          </div>

          {data.recent_reports.length === 0 ? (
            <EmptyState
              title="No Analyses Yet"
              description="Submit a news article URL, paste text, or upload a PDF to populate your verification ledger."
              action={
                <Link to="/analyze" className="tt-btn-primary px-4 py-2 text-xs inline-block">
                  Analyze First Article
                </Link>
              }
            />
          ) : (
            <div className="divide-y divide-[var(--tt-border)]">
              {data.recent_reports.map((rep) => (
                <Link
                  key={rep.id}
                  to={`/reports/${rep.id}`}
                  className="py-3 flex flex-wrap items-center justify-between gap-2 hover:bg-[var(--tt-surface-muted)]/40 px-2 rounded transition-colors"
                >
                  <div className="min-w-0 flex-1">
                    <p className="text-sm font-semibold truncate">{rep.title}</p>
                    <p className="text-xs text-[var(--tt-muted)]">
                      {rep.primary_category} • {rep.claims_count} claims •{" "}
                      {new Date(rep.created_at).toLocaleDateString()}
                    </p>
                  </div>
                  <VerdictBadge verdict={rep.overall_verdict} />
                </Link>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
