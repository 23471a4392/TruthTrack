import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useMutation } from "@tanstack/react-query";
import { FileText, FileUp, Globe, Loader2, Shield } from "lucide-react";
import { apiRequest } from "../api/client";
import { useToast } from "../hooks/useToast";
import type { ArticleDetail } from "../types";

type TabType = "url" | "text" | "upload";

const SAMPLE_PRESETS = [
  {
    label: "Load Sample: Climate & Population Brief",
    title: "2024 Global Climate & Demographic Milestones",
    author: "Editorial Staff",
    source: "sample-wire.org",
    text: "World Meteorological Organization data confirms 2024 as the warmest year on record at about 1.55°C above pre-industrial levels. Meanwhile, India has the world's largest population with over 1.425 billion residents, surpassing China according to UN DESA projections. However, some social media posts falsely claim childhood vaccines cause autism.",
  },
];

export function AnalyzePage() {
  const { notify } = useToast();
  const navigate = useNavigate();

  const [tab, setTab] = useState<TabType>("url");
  const [url, setUrl] = useState("");
  const [title, setTitle] = useState("");
  const [author, setAuthor] = useState("");
  const [sourceName, setSourceName] = useState("");
  const [publishedAt, setPublishedAt] = useState("");
  const [text, setText] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [autoVerify, setAutoVerify] = useState(true);
  const [errorMsg, setErrorMsg] = useState("");

  const urlMut = useMutation({
    mutationFn: () =>
      apiRequest<ArticleDetail>("/articles/analyze-url", {
        method: "POST",
        body: JSON.stringify({ url: url.trim(), auto_verify: autoVerify }),
      }),
    onSuccess: (art) => {
      notify("success", `Extracted ${art.claims.length} factual claim(s).`);
      navigate(`/reports/${art.id}`);
    },
    onError: (err: Error) => {
      setErrorMsg(err.message);
      notify("error", err.message);
    },
  });

  const textMut = useMutation({
    mutationFn: () =>
      apiRequest<ArticleDetail>("/articles/analyze-text", {
        method: "POST",
        body: JSON.stringify({
          title: title.trim() || undefined,
          author: author.trim() || undefined,
          source_name: sourceName.trim() || undefined,
          published_at: publishedAt.trim() || undefined,
          text,
          auto_verify: autoVerify,
        }),
      }),
    onSuccess: (art) => {
      notify("success", `Extracted ${art.claims.length} factual claim(s).`);
      navigate(`/reports/${art.id}`);
    },
    onError: (err: Error) => {
      setErrorMsg(err.message);
      notify("error", err.message);
    },
  });

  const uploadMut = useMutation({
    mutationFn: () => {
      const fd = new FormData();
      if (file) fd.append("file", file);
      fd.append("auto_verify", String(autoVerify));
      return apiRequest<ArticleDetail>("/articles/upload", {
        method: "POST",
        body: fd,
      });
    },
    onSuccess: (art) => {
      notify("success", `Document parsed and ${art.claims.length} claim(s) extracted.`);
      navigate(`/reports/${art.id}`);
    },
    onError: (err: Error) => {
      setErrorMsg(err.message);
      notify("error", err.message);
    },
  });

  const busy = urlMut.isPending || textMut.isPending || uploadMut.isPending;

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMsg("");
    if (tab === "url") {
      if (!/^https?:\/\/.+/i.test(url.trim())) {
        setErrorMsg("Enter a valid http:// or https:// URL.");
        return;
      }
      urlMut.mutate();
    } else if (tab === "text") {
      if (text.trim().length < 40) {
        setErrorMsg("Article text must be at least 40 characters long.");
        return;
      }
      textMut.mutate();
    } else {
      if (!file) {
        setErrorMsg("Select a .pdf or .txt file to analyze.");
        return;
      }
      uploadMut.mutate();
    }
  };

  return (
    <div className="space-y-6 max-w-4xl">
      <div>
        <p className="text-xs uppercase tracking-widest font-semibold text-[var(--tt-secondary)]">Article Analysis Engine</p>
        <h1 className="font-editorial text-2xl sm:text-3xl font-bold mt-1">Analyze a News Article or Document</h1>
        <p className="text-sm text-[var(--tt-muted)] mt-1">
          Extract clean main text, separate factual assertions from opinion, evaluate editorial transparency, and cross-check evidence.
        </p>
      </div>

      <div className="tt-card p-5 space-y-5">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[var(--tt-border)] pb-3">
          <div className="flex flex-wrap gap-2">
            {[
              { id: "url" as const, label: "Article URL", icon: Globe },
              { id: "text" as const, label: "Paste Article Text", icon: FileText },
              { id: "upload" as const, label: "Upload PDF / TXT", icon: FileUp },
            ].map((item) => {
              const Icon = item.icon;
              return (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => {
                    setTab(item.id);
                    setErrorMsg("");
                  }}
                  className={`inline-flex items-center gap-1.5 px-3.5 py-2 rounded text-xs font-semibold ${
                    tab === item.id ? "bg-[var(--tt-primary)] text-[#FFFCF6]" : "tt-btn-secondary"
                  }`}
                >
                  <Icon className="w-3.5 h-3.5" /> {item.label}
                </button>
              );
            })}
          </div>

          {tab === "text" && (
            <button
              type="button"
              onClick={() => {
                const p = SAMPLE_PRESETS[0];
                setTitle(p.title);
                setAuthor(p.author);
                setSourceName(p.source);
                setText(p.text);
                setErrorMsg("");
              }}
              className="text-xs font-semibold text-[var(--tt-primary)] hover:underline"
            >
              {SAMPLE_PRESETS[0].label}
            </button>
          )}
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          {tab === "url" && (
            <div className="space-y-2">
              <label htmlFor="analyze-url" className="block text-xs font-semibold uppercase tracking-wider text-[var(--tt-muted)]">
                Public News Article URL
              </label>
              <input
                id="analyze-url"
                type="url"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                placeholder="https://www.reuters.com/world/..."
                className="tt-input w-full px-3.5 py-2.5 text-sm"
              />
              <p className="text-xs text-[var(--tt-muted)] flex items-center gap-1.5">
                <Shield className="w-3.5 h-3.5 text-[var(--tt-primary)]" />
                Protected by SSRF validation: private networks, localhost, and cloud metadata IPs are blocked.
              </p>
            </div>
          )}

          {tab === "text" && (
            <div className="space-y-3">
              <div className="grid sm:grid-cols-2 gap-3">
                <div>
                  <label htmlFor="art-title" className="block text-xs font-semibold uppercase tracking-wider text-[var(--tt-muted)] mb-1">
                    Article Headline
                  </label>
                  <input
                    id="art-title"
                    type="text"
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                    placeholder="Optional headline"
                    className="tt-input w-full px-3 py-2 text-sm"
                  />
                </div>
                <div>
                  <label htmlFor="art-author" className="block text-xs font-semibold uppercase tracking-wider text-[var(--tt-muted)] mb-1">
                    Author
                  </label>
                  <input
                    id="art-author"
                    type="text"
                    value={author}
                    onChange={(e) => setAuthor(e.target.value)}
                    placeholder="Optional author name"
                    className="tt-input w-full px-3 py-2 text-sm"
                  />
                </div>
                <div>
                  <label htmlFor="art-source" className="block text-xs font-semibold uppercase tracking-wider text-[var(--tt-muted)] mb-1">
                    Publisher / Domain
                  </label>
                  <input
                    id="art-source"
                    type="text"
                    value={sourceName}
                    onChange={(e) => setSourceName(e.target.value)}
                    placeholder="e.g. apnews.com"
                    className="tt-input w-full px-3 py-2 text-sm"
                  />
                </div>
                <div>
                  <label htmlFor="art-date" className="block text-xs font-semibold uppercase tracking-wider text-[var(--tt-muted)] mb-1">
                    Publication Date
                  </label>
                  <input
                    id="art-date"
                    type="date"
                    value={publishedAt}
                    onChange={(e) => setPublishedAt(e.target.value)}
                    className="tt-input w-full px-3 py-2 text-sm"
                  />
                </div>
              </div>

              <div>
                <label htmlFor="art-body" className="block text-xs font-semibold uppercase tracking-wider text-[var(--tt-muted)] mb-1">
                  Article Body Text *
                </label>
                <textarea
                  id="art-body"
                  rows={8}
                  value={text}
                  onChange={(e) => setText(e.target.value)}
                  placeholder="Paste the full text of the news article..."
                  className="tt-input w-full px-3.5 py-2.5 text-sm"
                />
              </div>
            </div>
          )}

          {tab === "upload" && (
            <div className="space-y-2">
              <label className="block border border-dashed border-[var(--tt-border)] rounded p-8 text-center cursor-pointer hover:bg-[var(--tt-surface-muted)]/40">
                <input
                  type="file"
                  accept=".pdf,.txt"
                  className="sr-only"
                  onChange={(e) => setFile(e.target.files?.[0] || null)}
                />
                <FileUp className="w-6 h-6 mx-auto mb-2 text-[var(--tt-primary)]" />
                <p className="text-sm font-semibold">{file ? file.name : "Click to choose a PDF or TXT article file"}</p>
                <p className="text-xs text-[var(--tt-muted)] mt-1">
                  Validates file signature &amp; size (max 10 MB). Uploaded files are parsed safely as text only.
                </p>
              </label>
            </div>
          )}

          <label className="flex items-center gap-2 text-sm cursor-pointer">
            <input
              type="checkbox"
              checked={autoVerify}
              onChange={(e) => setAutoVerify(e.target.checked)}
              className="rounded accent-[var(--tt-primary)]"
            />
            <span>Automatically run fact verification immediately after claim extraction</span>
          </label>
          <p className="text-xs text-[var(--tt-muted)]">
            Uncheck if you want to review, add, edit, or remove extracted claims manually before running verification.
          </p>

          {errorMsg && (
            <div role="alert" className="text-xs text-[var(--tt-danger)] bg-[var(--tt-danger-soft)] px-3.5 py-2.5 rounded space-y-1">
              <p className="font-semibold">{errorMsg}</p>
              {tab === "url" && (
                <button
                  type="button"
                  onClick={() => {
                    setTab("text");
                    setErrorMsg("");
                  }}
                  className="underline font-medium"
                >
                  Switch to Paste Article Text instead
                </button>
              )}
            </div>
          )}

          <div className="flex justify-end">
            <button type="submit" disabled={busy} className="tt-btn-primary px-5 py-2.5 text-sm inline-flex items-center gap-2">
              {busy && <Loader2 className="w-4 h-4 animate-spin" />}
              {busy ? "Processing Pipeline..." : autoVerify ? "Extract & Verify Article" : "Extract Claims Only"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
