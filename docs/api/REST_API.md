# TruthTrack REST API Reference

Base URL: `/api/v1`

## Authentication & Settings
- `POST /auth/register` — Register a new researcher account and receive JWT access token.
- `POST /auth/login` — Authenticate with email or username and password.
- `POST /auth/logout` — Record logout audit event.
- `GET /auth/me` — Retrieve authenticated user profile and preferences.
- `PUT /auth/profile` — Update full name, organization, bio, and avatar.
- `PUT /auth/password` — Change account password (verifies current password + strength policy).
- `PUT /auth/settings` — Persist theme, notification, history, and privacy preferences.
- `GET /auth/export` — Export user account metadata and private analysis history as JSON.
- `DELETE /auth/account` — Permanently delete user account and cascaded private records.

## Article Analysis, Claims & Reports
- `POST /articles/analyze-url` — Fetch, strip boilerplate, extract claims, assess credibility, and verify.
- `POST /articles/analyze-text` — Analyze pasted article text with optional metadata.
- `POST /articles/upload` — Upload `.pdf` or `.txt` news article for extraction and verification.
- `GET /articles/{article_id}` — Fetch full article analysis, claims, credibility, and evidence matches.
- `POST /articles/{article_id}/claims` — Manually add a claim to an article analysis.
- `PUT /articles/{article_id}/claims/{claim_id}` — Edit claim text, category, or priority.
- `DELETE /articles/{article_id}/claims/{claim_id}` — Remove a claim from an article.
- `POST /articles/{article_id}/verify` — Re-run fact verification on all claims in an article.
- `POST /claims/verify-single` — Verify an individual standalone claim.
- `POST /claims/{claim_id}/followup` — Ask follow-up questions grounded in retrieved evidence.
- `GET /articles/{article_id}/report/json` — Download structured JSON dossier.
- `GET /articles/{article_id}/report/pdf` — Download formatted PDF dossier.

## Dashboard, History, Explorer & Telemetry
- `GET /stats/platform` — Public DB-backed platform verification totals.
- `GET /system/providers` — External provider configuration & Demo/Local Mode status.
- `GET /dashboard` — Authenticated user KPIs, 7-day trends, category breakdown, and verdict distribution.
- `GET /history` — Paginated, searchable, filterable, sortable user analysis history.
- `DELETE /history/{history_id}` — Delete a private report from history.
- `POST /history/bulk-delete` — Bulk delete selected history records.
- `GET /explorer` — Public news explorer with category/verdict filters and disputed/verified spotlights.
