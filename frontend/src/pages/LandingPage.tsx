import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useMutation, useQuery } from "@tanstack/react-query";
import {
  ArrowRight,
  BookOpen,
  CheckCircle2,
  Compass,
  Database,
  FileSearch,
  FileText,
  FileUp,
  Globe,
  Layers,
  Moon,
  Scale,
  ShieldAlert,
  ShieldCheck,
  Sun,
  X,
} from "lucide-react";
import { apiRequest } from "../api/client";
import { useAuth } from "../hooks/useAuth";
import { useToast } from "../hooks/useToast";
import { VerdictBadge } from "../components/VerdictBadge";
import type { ArticleDetail, ExplorerResponse, PlatformStats } from "../types";

type InputMode = "url" | "text" | "upload";

export function LandingPage() {
  const { user, theme, toggleTheme } = useAuth();
  const { notify } = useToast();
  const navigate = useNavigate();

  const [mode, setMode] = useState<InputMode>("url");
  const [urlInput, setUrlInput] = useState("");
  const [titleInput, setTitleInput] = useState("");
  const [textInput, setTextInput] = useState("");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [formError, setFormError] = useState("");
  const [legalModal, setLegalModal] = useState<"privacy" | "terms" | "contact" | null>(null);

  const { data: stats } = useQuery({
    queryKey: ["platform-stats"],
    queryFn: () => apiRequest<PlatformStats>("/stats/platform"),
  });

  const { data: explorer } = useQuery({
    queryKey: ["landing-explorer"],
    queryFn: () => apiRequest<ExplorerResponse>("/explorer"),
  });

  const analyzeUrlMut = useMutation({
    mutationFn: (url: string) =>
      apiRequest<ArticleDetail>("/articles/analyze-url", {
        method: "POST",
        body: JSON.stringify({ url, auto_verify: true }),
      }),
    onSuccess: (article) => {
      notify("success", `Extracted and checked ${article.claims.length} factual claim(s).`);
      navigate(`/reports/${article.id}`);
    },
    onError: (err: Error) => {
      setFormError(err.message);
      notify("error", err.message);
    },
  });

  const analyzeTextMut = useMutation({
    mutationFn: () =>
      apiRequest<ArticleDetail>("/articles/analyze-text", {
        method: "POST",
        body: JSON.stringify({ title: titleInput || undefined, text: textInput, auto_verify: true }),
      }),
    onSuccess: (article) => {
      notify("success", `Analyzed text and extracted ${article.claims.length} claim(s).`);
      navigate(`/reports/${article.id}`);
    },
    onError: (err: Error) => {
      setFormError(err.message);
      notify("error", err.message);
    },
  });

  const uploadMut = useMutation({
    mutationFn: (file: File) => {
      const fd = new FormData();
      fd.append("file", file);
      fd.append("auto_verify", "true");
      return apiRequest<ArticleDetail>("/articles/upload", {
        method: "POST",
        body: fd,
      });
    },
    onSuccess: (article) => {
      notify("success", `Document parsed (${article.claims.length} claims extracted).`);
      navigate(`/reports/${article.id}`);
    },
    onError: (err: Error) => {
      setFormError(err.message);
      notify("error", err.message);
    },
  });

  const isBusy = analyzeUrlMut.isPending || analyzeTextMut.isPending || uploadMut.isPending;

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setFormError("");
    if (mode === "url") {
      const trimmed = urlInput.trim();
      if (!trimmed || !/^https?:\/\/.+/i.test(trimmed)) {
        setFormError("Please enter a valid http:// or https:// news article URL.");
        return;
      }
      analyzeUrlMut.mutate(trimmed);
    } else if (mode === "text") {
      if (textInput.trim().length < 40) {
        setFormError("Please paste at least 40 characters of article content.");
        return;
      }
      analyzeTextMut.mutate();
    } else {
      if (!selectedFile) {
        setFormError("Please select a .pdf or .txt document to upload.");
        return;
      }
      uploadMut.mutate(selectedFile);
    }
  };

  const scrollToSection = (id: string) => {
    const el = document.getElementById(id);
    if (el) el.scrollIntoView({ behavior: "smooth" });
  };

  return (
    <div className="min-h-screen bg-[var(--tt-bg)] text-[var(--tt-text)] flex flex-col">
      {/* Top Editorial Navigation */}
      <header className="border-b border-[var(--tt-border)] bg-[var(--tt-surface)] sticky top-0 z-30">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
          <Link to="/" className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded bg-[var(--tt-primary)] text-[#FFFCF6] flex items-center justify-center">
              <Scale className="w-4 h-4" />
            </div>
            <div>
              <span className="font-editorial font-bold text-xl tracking-tight">TruthTrack</span>
              <span className="hidden sm:inline-block ml-2 text-[11px] uppercase tracking-widest text-[var(--tt-secondary)] font-semibold">
                Investigative Verification
              </span>
            </div>
          </Link>

          <nav className="hidden md:flex items-center gap-6 text-sm font-medium" aria-label="Primary navigation">
            <button type="button" onClick={() => window.scrollTo({ top: 0, behavior: "smooth" })} className="hover:text-[var(--tt-primary)]">
              Home
            </button>
            <button type="button" onClick={() => scrollToSection("how-it-works")} className="hover:text-[var(--tt-primary)]">
              How It Works
            </button>
            <Link to="/explorer" className="hover:text-[var(--tt-primary)]">
              Explore
            </Link>
            <button type="button" onClick={() => scrollToSection("about")} className="hover:text-[var(--tt-primary)]">
              About
            </button>
          </nav>

          <div className="flex items-center gap-2.5">
            <button
              type="button"
              onClick={toggleTheme}
              aria-label="Toggle color theme"
              className="p-2 rounded border border-[var(--tt-border)] hover:bg-[var(--tt-surface-muted)]"
            >
              {theme === "light" ? <Moon className="w-4 h-4" /> : <Sun className="w-4 h-4" />}
            </button>
            {user ? (
              <Link to="/dashboard" className="tt-btn-primary px-4 py-2 text-sm inline-flex items-center gap-1.5">
                Dashboard <ArrowRight className="w-3.5 h-3.5" />
              </Link>
            ) : (
              <>
                <Link to="/login" className="tt-btn-secondary px-3.5 py-2 text-sm">
                  Sign In
                </Link>
                <Link to="/register" className="tt-btn-primary px-3.5 py-2 text-sm hidden sm:inline-flex">
                  Get Started
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="border-b border-[var(--tt-border)] bg-[var(--tt-surface)]/50">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 py-10 sm:py-14 grid lg:grid-cols-12 gap-8 items-start">
          <div className="lg:col-span-7 space-y-5">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded border border-[var(--tt-secondary)]/40 bg-[var(--tt-secondary-soft)] text-[var(--tt-secondary)] text-xs font-semibold uppercase tracking-wider">
              <ShieldCheck className="w-3.5 h-3.5" />
              Question Every Claim. Discover the Truth.
            </div>
            <h1 className="font-editorial text-3xl sm:text-5xl font-bold leading-[1.12] tracking-tight">
              Don&apos;t Just Read the News. Verify It.
            </h1>
            <p className="text-base sm:text-lg text-[var(--tt-muted)] leading-relaxed max-w-2xl">
              TruthTrack deconstructs news articles into atomic factual claims, cross-checks them against primary institutional records and fact-check registries, and surfaces supporting vs. contradicting evidence with full source transparency.
            </p>

            {/* Primary Verification Workbench */}
            <div className="tt-card p-4 sm:p-5 space-y-4">
              <div className="flex flex-wrap gap-2 border-b border-[var(--tt-border)] pb-3">
                <button
                  type="button"
                  onClick={() => {
                    setMode("url");
                    setFormError("");
                  }}
                  className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded text-xs font-semibold ${
                    mode === "url" ? "bg-[var(--tt-primary)] text-[#FFFCF6]" : "tt-btn-secondary"
                  }`}
                >
                  <Globe className="w-3.5 h-3.5" /> Article URL
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setMode("text");
                    setFormError("");
                  }}
                  className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded text-xs font-semibold ${
                    mode === "text" ? "bg-[var(--tt-primary)] text-[#FFFCF6]" : "tt-btn-secondary"
                  }`}
                >
                  <FileText className="w-3.5 h-3.5" /> Paste Text
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setMode("upload");
                    setFormError("");
                  }}
                  className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded text-xs font-semibold ${
                    mode === "upload" ? "bg-[var(--tt-primary)] text-[#FFFCF6]" : "tt-btn-secondary"
                  }`}
                >
                  <FileUp className="w-3.5 h-3.5" /> Upload Document (PDF/TXT)
                </button>
              </div>

              <form onSubmit={handleSubmit} className="space-y-3">
                {mode === "url" && (
                  <div className="flex flex-col sm:flex-row gap-2.5">
                    <input
                      type="url"
                      value={urlInput}
                      onChange={(e) => setUrlInput(e.target.value)}
                      placeholder="https://example.com/news/global-report"
                      aria-label="News article URL"
                      className="tt-input flex-1 px-3.5 py-2.5 text-sm"
                    />
                    <button type="submit" disabled={isBusy} className="tt-btn-primary px-5 py-2.5 text-sm whitespace-nowrap">
                      {isBusy ? "Analyzing..." : "Analyze Article"}
                    </button>
                  </div>
                )}

                {mode === "text" && (
                  <div className="space-y-2.5">
                    <input
                      type="text"
                      value={titleInput}
                      onChange={(e) => setTitleInput(e.target.value)}
                      placeholder="Optional headline or article title"
                      className="tt-input w-full px-3.5 py-2 text-sm"
                    />
                    <textarea
                      rows={4}
                      value={textInput}
                      onChange={(e) => setTextInput(e.target.value)}
                      placeholder="Paste full article text here..."
                      className="tt-input w-full px-3.5 py-2.5 text-sm"
                    />
                    <div className="flex justify-end">
                      <button type="submit" disabled={isBusy} className="tt-btn-primary px-5 py-2.5 text-sm">
                        {isBusy ? "Extracting & Verifying..." : "Analyze Article"}
                      </button>
                    </div>
                  </div>
                )}

                {mode === "upload" && (
                  <div className="space-y-3">
                    <label className="block border border-dashed border-[var(--tt-border)] rounded p-4 text-center cursor-pointer hover:bg-[var(--tt-surface-muted)]/50">
                      <input
                        type="file"
                        accept=".pdf,.txt"
                        className="sr-only"
                        onChange={(e) => setSelectedFile(e.target.files?.[0] || null)}
                      />
                      <FileUp className="w-5 h-5 mx-auto mb-1.5 text-[var(--tt-primary)]" />
                      <p className="text-sm font-medium">
                        {selectedFile ? selectedFile.name : "Choose a PDF or TXT news document"}
                      </p>
                      <p className="text-xs text-[var(--tt-muted)] mt-0.5">Max 10 MB • Text is extracted locally without executing files</p>
                    </label>
                    <div className="flex justify-end">
                      <button type="submit" disabled={isBusy} className="tt-btn-primary px-5 py-2.5 text-sm">
                        {isBusy ? "Parsing Document..." : "Analyze Article"}
                      </button>
                    </div>
                  </div>
                )}

                {formError && (
                  <div role="alert" className="text-xs text-[var(--tt-danger)] bg-[var(--tt-danger-soft)] px-3 py-2 rounded">
                    {formError}
                  </div>
                )}
              </form>

              <div className="flex flex-wrap items-center justify-between gap-2 pt-1 text-xs text-[var(--tt-muted)]">
                <span>Want to verify a single statement quickly?</span>
                <Link to="/claim-checker" className="font-semibold text-[var(--tt-primary)] hover:underline inline-flex items-center gap-1">
                  Open Individual Claim Checker <ArrowRight className="w-3 h-3" />
                </Link>
              </div>
            </div>
          </div>

          {/* Live Platform Telemetry Panel */}
          <div className="lg:col-span-5 space-y-4">
            <div className="tt-card p-5 space-y-4">
              <div className="flex items-center justify-between border-b border-[var(--tt-border)] pb-3">
                <div>
                  <p className="text-xs uppercase tracking-wider font-semibold text-[var(--tt-secondary)]">
                    Live Registry Metrics
                  </p>
                  <h2 className="font-editorial text-lg font-semibold">Platform Verification Ledger</h2>
                </div>
                <Database className="w-5 h-5 text-[var(--tt-primary)]" />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div className="p-3 rounded bg-[var(--tt-bg)] border border-[var(--tt-border)]">
                  <p className="text-xs text-[var(--tt-muted)]">Articles Analyzed</p>
                  <p className="font-editorial text-2xl font-bold mt-0.5">{stats?.total_articles_analyzed ?? "—"}</p>
                </div>
                <div className="p-3 rounded bg-[var(--tt-bg)] border border-[var(--tt-border)]">
                  <p className="text-xs text-[var(--tt-muted)]">Claims Extracted</p>
                  <p className="font-editorial text-2xl font-bold mt-0.5">{stats?.total_claims_checked ?? "—"}</p>
                </div>
                <div className="p-3 rounded bg-[var(--tt-bg)] border border-[var(--tt-border)]">
                  <p className="text-xs text-[var(--tt-muted)]">Verdicts Issued</p>
                  <p className="font-editorial text-2xl font-bold mt-0.5 text-[var(--tt-primary)]">
                    {stats?.verified_claims_count ?? "—"}
                  </p>
                </div>
                <div className="p-3 rounded bg-[var(--tt-bg)] border border-[var(--tt-border)]">
                  <p className="text-xs text-[var(--tt-muted)]">Indexed Sources</p>
                  <p className="font-editorial text-2xl font-bold mt-0.5">{stats?.active_sources_count ?? "—"}</p>
                </div>
              </div>

              <div className="p-3 rounded bg-[var(--tt-surface-muted)] text-xs text-[var(--tt-muted)] leading-relaxed">
                {stats?.demo_mode ? (
                  <span>
                    <strong className="text-[var(--tt-text)]">Demo / Local Mode active:</strong> Verifications check our curated primary-source corpus (UN, WHO, NASA, IPCC, IEA, IMF, World Bank, UNESCO). Claims outside this corpus are honestly marked{" "}
                    <span className="font-mono-code">INSUFFICIENT EVIDENCE</span>.
                  </span>
                ) : (
                  <span>Live external fact-check & search providers connected.</span>
                )}
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section id="how-it-works" className="max-w-7xl mx-auto px-4 sm:px-6 py-12 space-y-6 w-full">
        <div className="max-w-2xl">
          <p className="text-xs uppercase tracking-widest font-semibold text-[var(--tt-secondary)]">Methodology</p>
          <h2 className="font-editorial text-2xl sm:text-3xl font-bold mt-1">How TruthTrack Verifies Reporting</h2>
        </div>

        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {[
            {
              step: "01",
              title: "Clean Extraction",
              desc: "Strips navigation, ads, and sidebars from URLs, PDFs, or raw text with strict SSRF and file-header validation.",
              icon: FileSearch,
            },
            {
              step: "02",
              title: "Atomic Claim NLP",
              desc: "Separates verifiable assertions from commentary, deduplicates repeats, and tags entities, dates, and numbers.",
              icon: Layers,
            },
            {
              step: "03",
              title: "Evidence Comparison",
              desc: "Balances primary institutional records against contradicting reports, checking source dates and independence.",
              icon: Scale,
            },
            {
              step: "04",
              title: "Transparent Dossier",
              desc: "Separates article transparency scores from factual verdicts and exports audit-ready PDF & JSON reports.",
              icon: BookOpen,
            },
          ].map((item) => {
            const Icon = item.icon;
            return (
              <div key={item.step} className="tt-card p-5 space-y-2.5">
                <div className="flex items-center justify-between">
                  <span className="font-mono-code text-xs font-semibold text-[var(--tt-secondary)]">STEP {item.step}</span>
                  <Icon className="w-4 h-4 text-[var(--tt-primary)]" />
                </div>
                <h3 className="font-editorial text-lg font-semibold">{item.title}</h3>
                <p className="text-sm text-[var(--tt-muted)] leading-relaxed">{item.desc}</p>
              </div>
            );
          })}
        </div>
      </section>

      {/* Features & Recent Reports / Popular Claims */}
      <section className="border-y border-[var(--tt-border)] bg-[var(--tt-surface)]/40">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-12 grid lg:grid-cols-12 gap-8">
          <div className="lg:col-span-7 space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="font-editorial text-2xl font-bold">Recent Fact-Check Reports</h2>
              <Link to="/explorer" className="text-sm font-semibold text-[var(--tt-primary)] hover:underline inline-flex items-center gap-1">
                Explore All <Compass className="w-3.5 h-3.5" />
              </Link>
            </div>
            <div className="space-y-3">
              {(explorer?.articles || []).slice(0, 4).map((art) => (
                <Link
                  key={art.id}
                  to={`/reports/${art.id}`}
                  className="tt-card p-4 block hover:border-[var(--tt-primary)] transition-colors"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2 mb-1.5">
                    <span className="text-xs font-semibold uppercase tracking-wider text-[var(--tt-secondary)]">
                      {art.primary_category} • {art.claims_count} claims
                    </span>
                    <VerdictBadge verdict={art.overall_verdict} />
                  </div>
                  <h3 className="font-editorial text-base font-semibold">{art.title}</h3>
                  <p className="text-xs text-[var(--tt-muted)] mt-1 line-clamp-2">{art.summary}</p>
                </Link>
              ))}
            </div>
          </div>

          <div className="lg:col-span-5 space-y-4">
            <h2 className="font-editorial text-2xl font-bold">Popular Verified & Disputed Claims</h2>
            <div className="space-y-3">
              {[...(explorer?.recently_verified_claims || []).slice(0, 2), ...(explorer?.disputed_claims || []).slice(0, 2)].map(
                (claim) => (
                  <Link
                    key={claim.id}
                    to={`/reports/${claim.article_id}`}
                    className="tt-card p-4 block hover:border-[var(--tt-primary)] transition-colors space-y-2"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-mono-code text-xs text-[var(--tt-muted)]">{claim.category}</span>
                      <VerdictBadge verdict={claim.verification_result?.verdict} />
                    </div>
                    <p className="text-sm font-medium leading-snug">{claim.simplified_claim}</p>
                  </Link>
                )
              )}
            </div>
          </div>
        </div>
      </section>

      {/* About Section */}
      <section id="about" className="max-w-7xl mx-auto px-4 sm:px-6 py-12 grid md:grid-cols-3 gap-6 w-full">
        <div className="tt-card p-5 space-y-2">
          <CheckCircle2 className="w-5 h-5 text-[var(--tt-primary)]" />
          <h3 className="font-editorial text-lg font-semibold">Zero Fabricated Citations</h3>
          <p className="text-sm text-[var(--tt-muted)] leading-relaxed">
            TruthTrack never invents source URLs, quotes, or verdicts. When evidence is absent, claims are explicitly labeled Unverified or Insufficient Evidence.
          </p>
        </div>
        <div className="tt-card p-5 space-y-2">
          <ShieldAlert className="w-5 h-5 text-[var(--tt-accent)]" />
          <h3 className="font-editorial text-lg font-semibold">Credibility ≠ Truthfulness</h3>
          <p className="text-sm text-[var(--tt-muted)] leading-relaxed">
            Publisher transparency and sensationalism scores are strictly separated from individual claim verification so domain reputation never replaces evidence.
          </p>
        </div>
        <div className="tt-card p-5 space-y-2">
          <Scale className="w-5 h-5 text-[var(--tt-secondary)]" />
          <h3 className="font-editorial text-lg font-semibold">Modular Provider Architecture</h3>
          <p className="text-sm text-[var(--tt-muted)] leading-relaxed">
            Connect Google Fact Check Tools, NewsAPI, Programmable Search, or an LLM via backend environment variables without changing application code.
          </p>
        </div>
      </section>

      {/* Footer */}
      <footer className="mt-auto border-t border-[var(--tt-border)] bg-[var(--tt-surface)]">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-6 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-[var(--tt-muted)]">
          <p>© {new Date().getFullYear()} TruthTrack — Editorial Verification & Fact-Checking Platform</p>
          <div className="flex items-center gap-5">
            <button type="button" onClick={() => setLegalModal("privacy")} className="hover:text-[var(--tt-text)]">
              Privacy Policy
            </button>
            <button type="button" onClick={() => setLegalModal("terms")} className="hover:text-[var(--tt-text)]">
              Terms of Verification
            </button>
            <button type="button" onClick={() => setLegalModal("contact")} className="hover:text-[var(--tt-text)]">
              Contact Editorial Desk
            </button>
          </div>
        </div>
      </footer>

      {legalModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4" role="dialog" aria-modal="true">
          <div className="tt-card max-w-lg w-full p-5 space-y-3">
            <div className="flex items-center justify-between">
              <h3 className="font-editorial text-lg font-bold capitalize">
                {legalModal === "privacy"
                  ? "Privacy & Data Isolation"
                  : legalModal === "terms"
                    ? "Terms of Fact-Check Use"
                    : "Contact TruthTrack"}
              </h3>
              <button type="button" onClick={() => setLegalModal(null)} aria-label="Close dialog">
                <X className="w-4 h-4" />
              </button>
            </div>
            <p className="text-sm text-[var(--tt-muted)] leading-relaxed">
              {legalModal === "privacy" &&
                "Private analyses, uploaded documents, and history records are isolated per authenticated account. Passwords are salted and hashed with PBKDF2-SHA256, and users may export or permanently delete their account data at any time from Settings."}
              {legalModal === "terms" &&
                "TruthTrack provides automated claim extraction and evidence retrieval to assist journalists and readers. Confidence scores indicate source coverage rather than absolute certainty; always inspect primary source URLs directly."}
              {legalModal === "contact" &&
                "Editorial & security inquiries: editorial@truthtrack.local. Demo researcher credentials for local evaluation: demo@truthtrack.local / TruthTrack2026!"}
            </p>
            <div className="flex justify-end pt-1">
              <button type="button" onClick={() => setLegalModal(null)} className="tt-btn-primary px-4 py-1.5 text-xs">
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
