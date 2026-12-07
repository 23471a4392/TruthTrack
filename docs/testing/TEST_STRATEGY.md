# TruthTrack Testing Strategy

## 1. Backend Testing (`pytest`)
- **Authentication & Data Isolation**: Registration validation, weak/reused password checks, reserved usernames, JWT expiry & revocation on logout, cross-user BOLA (`403`/`404`) guards.
- **Security & Ingestion**: SSRF IPv4/IPv6/credential/redirect blocking, `.pdf` magic-byte & `.txt` binary checks, traversal filename sanitization, rate-limit `429` + `Retry-After`.
- **NLP & Verification**: Opinion vs. factual filtering, TF-IDF + Jaccard deduplication, 8-language detection, primary-source matching (`TRUE`, `FALSE`, `INSUFFICIENT EVIDENCE`), follow-up Q&A intents.
- **Exports & Ops**: PDF (`%PDF`), JSON, CSV, and Markdown report generation, `/health`, `/ready`, `/system/version`, `/audit-logs`.

## 2. Frontend Testing (`vitest` + `@testing-library/react`)
- **Component Unit Tests**: `VerdictBadge`, `StatCard`, `ConfidenceMeter`, `SourceTierBadge`, `CopyButton`, `PaginationControls`, `VerdictLegend`, `AuditActivityPanel`, `ReadingTimePill`, `ErrorBoundary`, `ConfirmDialog`, `StateBlocks`.
- **Hooks & Utils**: `useSearchShortcut`, `useDebounce`, `formatters`.
- **Route & Page Workflows**: `LandingPage`, `LoginPage`, `RegisterPage`, `AnalyzePage`, `ClaimCheckerPage`, `ExplorerPage`, `ReportDetailPage`, `DashboardPage`, `HistoryPage`, `SettingsPage`.
