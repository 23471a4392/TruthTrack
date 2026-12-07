# TruthTrack Engineering Roadmap (102-Milestone Plan)

This roadmap tracks independently implementable engineering tasks across backend security, NLP extraction, evidence verification, frontend accessibility/UX, testing, and deployment readiness.

## Existing Foundation & Initial Branches (PRs #1–#12)
- [x] Core FastAPI + React/TypeScript editorial platform (`main` baseline)
- [x] PR #1–#12: Initial feature exploration branches (CSV export, audit logs, lazy routes, readiness probe, claim priority, text metrics, domain tier, history CSV, explorer categories, badge a11y, error boundary, keyboard shortcut)

## Track 1: Governance, CI/CD & Operational Observability (PRs #13–#20)
- [ ] #13: Engineering Roadmap & Contributing Guide (`ROADMAP.md`, `CONTRIBUTING.md`)
- [ ] #14: GitHub Actions CI pipeline (`.github/workflows/ci.yml`)
- [ ] #15: PR & Issue Templates (`.github/PULL_REQUEST_TEMPLATE.md`, `.github/ISSUE_TEMPLATE/`)
- [ ] #16: Database connectivity readiness probe (`GET /ready`)
- [ ] #17: Request ID & latency timing headers middleware (`X-Request-ID`, `X-Process-Time-Ms`)
- [ ] #18: Security response headers middleware (`nosniff`, `DENY`, `Referrer-Policy`)
- [ ] #19: System runtime & dialect diagnostics endpoint (`GET /api/v1/system/version`)
- [ ] #20: Pytest & project configuration (`backend/pytest.ini`)

## Track 2: Security, Authentication & Rate-Limiting Hardening (PRs #21–#35)
- [ ] #21: Rate-limiter quota tracking & `Retry-After` response headers
- [ ] #22: Paginated user-isolated audit log API (`GET /api/v1/audit-logs`)
- [ ] #23: SSRF IPv6 & obfuscated IP literal hardening tests
- [ ] #24: JWT token revocation blacklist on logout (`TokenBlacklist`)
- [ ] #25: Login brute-force throttling guard helper & tests
- [ ] #26: Password reuse prevention on password change
- [ ] #27: Reserved username policy & normalization guard
- [ ] #28: HTML metadata escaping utility (`escape_html_meta`)
- [ ] #29: Upload filename path-traversal sanitization (`sanitize_filename`)
- [ ] #30: Account deletion confirmation audit guard
- [ ] #31: Session metadata endpoint (`GET /api/v1/auth/session-info`)
- [ ] #32: Strict CORS origin validator preventing wildcard credentials
- [ ] #33: Auth payload length & schema boundary test suite
- [ ] #34: User audit log CSV export (`GET /api/v1/audit-logs/export`)
- [ ] #35: Security architecture & threat model documentation (`docs/security/THREAT_MODEL.md`)

## Track 3: Article Extraction, NLP & Fact Verification Engine (PRs #36–#55)
- [ ] #36: Article reading time & sentence metrics utility (`compute_text_metrics`)
- [ ] #37: Publisher provenance domain tier classifier (`classify_domain_tier`)
- [ ] #38: Financial & statistical figure normalizer (`extract_normalized_figures`)
- [ ] #39: Quoted attribution speaker extractor (`extract_attributed_speaker`)
- [ ] #40: Multi-language stopword detection expansion (Portuguese & Italian)
- [ ] #41: Boilerplate & cookie-banner cleaning filter expansion
- [ ] #42: Sensational headline clickbait signal detector (`detect_clickbait_signals`)
- [ ] #43: Publication date ISO parser & normalizer (`normalize_pub_date`)
- [ ] #44: Claim polarity & negation detector (`detect_claim_polarity`)
- [ ] #45: Batch claim importance re-ranker (`rerank_claims_by_importance`)
- [ ] #46: Claim triage priority endpoint (`PATCH /api/v1/articles/{id}/claims/{claim_id}/priority`)
- [ ] #47: Punctuation & whitespace normalization in claim deduplication
- [ ] #48: Selective claim re-verification (`POST /api/v1/articles/{id}/claims/{claim_id}/verify`)
- [ ] #49: Readability & lexical density metric helper
- [ ] #50: PDF metadata extraction & edge-case tests
- [ ] #51: Primary-source evidence corpus expansion (+6 verified institutional entries)
- [ ] #52: Claim-vs-evidence publication date freshness comparator
- [ ] #53: Independent domain diversity scorer (`compute_source_diversity`)
- [ ] #54: Selective-statistics missing context flagger
- [ ] #55: Claim categories reference endpoint (`GET /api/v1/claims/categories`)

## Track 4: Reports, Explorer, History & Corpus APIs (PRs #56–#72)
- [ ] #56: Audit-ready CSV claims & evidence matrix export (`GET /api/v1/articles/{id}/report/csv`)
- [ ] #57: Editorial Markdown dossier export (`GET /api/v1/articles/{id}/report/markdown`)
- [ ] #58: Authenticated analysis history CSV export (`GET /api/v1/history/export/csv`)
- [ ] #59: Explorer 11-category breakdown (`GET /api/v1/explorer/categories`)
- [ ] #60: Async analysis status polling endpoint (`GET /api/v1/articles/{id}/status`)
- [ ] #61: Dedicated credibility assessment endpoint (`GET /api/v1/articles/{id}/credibility`)
- [ ] #62: Flattened Evidence Explorer endpoint with stance filter (`GET /api/v1/articles/{id}/evidence`)
- [ ] #63: Recompute credibility endpoint (`POST /api/v1/articles/{id}/recompute-credibility`)
- [ ] #64: Public verified claim keyword search (`GET /api/v1/claims/search`)
- [ ] #65: Indexed evidence sources directory (`GET /api/v1/sources`)
- [ ] #66: Dashboard verdict ratio summary (`GET /api/v1/dashboard/verdict-summary`)
- [ ] #67: History date-range & pagination edge-case test suite
- [ ] #68: Saved report download audit list (`GET /api/v1/reports/saved`)
- [ ] #69: External provider adapter unit tests (mocked HTTP)
- [ ] #70: Follow-up Q&A intent routing unit tests
- [ ] #71: ReportLab PDF special-character escaping & multi-claim tests
- [ ] #72: Database inspection & stats CLI script (`scripts/db_inspect.py`)

## Track 5: Frontend Components, Accessibility, UX & Tests (PRs #73–#95)
- [ ] #73: Route-level `React.lazy()` code splitting & Vite manual chunks
- [ ] #74: Accessible `VerdictBadge` with ARIA descriptions & keyboard focus
- [ ] #75: React `ErrorBoundary` wrapper with recovery action
- [ ] #76: `/` keyboard shortcut search focus hook (`useSearchShortcut`)
- [ ] #77: Reusable `StatCard` KPI component & unit tests
- [ ] #78: Reusable `ConfidenceMeter` visual indicator & unit tests
- [ ] #79: Reusable `SourceTierBadge` component & unit tests
- [ ] #80: Reusable `CopyButton` clipboard action & unit tests
- [ ] #81: Reusable `PaginationControls` component & unit tests
- [ ] #82: Wire CSV & Markdown download buttons into `ReportDetailPage`
- [ ] #83: Wire History CSV export button into `HistoryPage`
- [ ] #84: Wire `SourceTierBadge` & `ConfidenceMeter` into `ReportDetailPage` & `ClaimCheckerPage`
- [ ] #85: Add `AuditActivityPanel` to `SettingsPage`
- [ ] #86: Add reading-time estimation formatter & pill component
- [ ] #87: Add date & confidence percentage formatters (`utils/formatters.ts`)
- [ ] #88: Add `VerdictLegend` reference modal explaining all 8 verdicts
- [ ] #89: Wire `VerdictLegend` trigger onto `ExplorerPage` & `ClaimCheckerPage`
- [ ] #90: Add `useDebounce` hook for Explorer & History search inputs
- [ ] #91: Add Escape-key dismissal to `ConfirmDialog` & unit tests
- [ ] #92: Add unit tests for `StateBlocks` (`SkeletonRows`, `ErrorBanner`, `EmptyState`)
- [ ] #93: Add `AnalyzePage` validation & sample preset unit tests
- [ ] #94: Add `DashboardPage` KPI & visualization unit tests
- [ ] #95: Add `SettingsPage` profile & provider status unit tests

## Track 6: Documentation, Containerization & Final Verification (PRs #96–#102)
- [ ] #96: QA & test strategy documentation (`docs/testing/TEST_STRATEGY.md`)
- [ ] #97: Production deployment checklist (`docs/deployment/PRODUCTION_CHECKLIST.md`)
- [ ] #98: Backend container configuration (`backend/Dockerfile`, `.dockerignore`)
- [ ] #99: Frontend container & Nginx proxy (`frontend/Dockerfile`, `frontend/nginx.conf`)
- [ ] #100: Multi-service `docker-compose.yml` (PostgreSQL + Backend + Frontend)
- [ ] #101: Comprehensive `README.md` update with new APIs, Docker, and test metrics
- [ ] #102: Final milestone completion update across `TASKS.md` & `ROADMAP.md`
