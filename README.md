# TruthTrack — AI-Powered News Verification & Fact-Checking Platform

> **"Question Every Claim. Discover the Truth."**

TruthTrack is a full-stack editorial fact-checking and news verification platform. It accepts news article URLs, raw article text, PDF/TXT uploads, or standalone factual statements; extracts and deduplicates verifiable claims; separates factual assertions from commentary; evaluates editorial credibility separately from claim truthfulness; compares supporting vs. contradicting sources; and generates downloadable PDF and JSON dossiers.

---

## Key Features

- **Multi-Source Article Ingestion**: Analyze public news URLs (with SSRF protection and HTML boilerplate stripping), direct pasted text, or uploaded `.pdf` / `.txt` documents (with file signature and size validation).
- **Automated Claim Extraction & Manual Curation**: Separates factual statements from opinions, detects near-duplicate claims, tags entities (`PERSON`, `ORG`, `LOCATION`, `DATE`, `NUMBER`), classifies into 11 editorial categories, and lets users add, edit, or delete claims before re-verifying.
- **Evidence-Based Fact Verification Engine**: Supports 8 transparent verdicts (`TRUE`, `MOSTLY TRUE`, `PARTIALLY TRUE`, `MISLEADING`, `MOSTLY FALSE`, `FALSE`, `UNVERIFIED`, `INSUFFICIENT EVIDENCE`). Never fabricates URLs or guesses verdicts when evidence is missing.
- **Evidence Explorer**: Side-by-side comparison of Supporting vs. Contradicting sources with publication dates, primary/secondary/fact-check source tiers, relevance scores, credibility indicators, and same-domain independence warnings.
- **Separate Article Credibility Assessment**: Evaluates publisher transparency, author attribution, citation density, sensationalism, and headline–body consistency independently from individual claim verdicts.
- **Individual Claim Checker & Follow-Up Q&A**: Verify standalone statements and ask follow-up questions grounded in retrieved evidence.
- **Authenticated Dashboard & Analysis History**: Real database-backed KPIs, Recharts trend/verdict/category visualizations, search/date/verdict/category filters, sorting, single/bulk delete with confirmation, and strict per-user data isolation.
- **PDF & JSON Report Generation**: Download formatted PDF dossiers (`ReportLab`), structured JSON reports, or print-friendly views.
- **Modular API Provider Architecture & Demo/Local Mode**: Supports Google Fact Check Tools API, NewsAPI, Programmable Search, and OpenAI-compatible LLM endpoints, while operating transparently in Demo/Local Mode with a curated primary-source corpus when credentials are absent.

---

## Architecture Overview

```text
TruthTrack/
├── backend/
│   ├── alembic/                  # Database migration configuration
│   ├── app/
│   │   ├── api/                  # FastAPI routers (auth, articles/claims/reports, dashboard/explorer)
│   │   ├── core/                 # Settings, PBKDF2 hashing, JWT, rate limiting, SSRF protection
│   │   ├── database/             # SQLAlchemy engine, session, seed initializer
│   │   ├── integrations/         # Provider adapters (Google FactCheck, Search, LLM, Local Corpus)
│   │   ├── models/               # 15 normalized relational SQLAlchemy models
│   │   ├── schemas/              # Pydantic v2 request/response schemas
│   │   └── services/             # Extraction, NLP similarity, verification, credibility, PDF reports
│   ├── tests/                    # Pytest integration & security test suite
│   ├── alembic.ini
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/                  # Typed REST client & file download helper
│   │   ├── components/           # Verdict badges, confirm modals, skeletons/empty/error states
│   │   ├── hooks/                # Auth & Toast contexts
│   │   ├── layouts/              # Collapsible editorial sidebar & responsive shell
│   │   ├── pages/                # Landing, Auth, Analyze, ReportDetail, ClaimChecker, Dashboard, History, Explorer, Settings
│   │   └── types/                # Strict TypeScript domain interfaces
│   ├── tests/                    # Vitest + React Testing Library suite
│   ├── package.json
│   └── vite.config.ts
├── docs/                         # Architecture, API, and Database docs
├── .env.example
├── START_WEBSITE.bat
├── STOP_WEBSITE.bat
└── TASKS.md
```

---

## Prerequisites

- **Python**: 3.11 or 3.12
- **Node.js**: 18+ (tested with Node v24.14.0) & **npm**

---

## Installation & Setup

### 1. Environment Configuration
Copy `.env.example` to `.env` in the `TruthTrack/` root (and customize `SECRET_KEY` for production):

```powershell
copy .env.example .env
```

Optional external provider keys (leave blank to run in **Demo / Local Corpus Mode**):
- `GOOGLE_FACTCHECK_API_KEY` — Google Fact Check Tools API
- `NEWS_API_KEY` — Live news discovery feed
- `SEARCH_API_KEY` & `SEARCH_API_ENGINE_ID` — Web search retrieval
- `LLM_API_KEY`, `LLM_BASE_URL`, `LLM_MODEL` — LLM synthesis for follow-up explanations

### 2. Backend Setup
```powershell
cd backend
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 3. Database Setup
The SQLite database (`truthtrack.db`, PostgreSQL-compatible via `DATABASE_URL`) initializes and seeds automatically on backend startup. To run Alembic migrations manually:

```powershell
cd backend
.venv\Scripts\alembic.exe upgrade head
```

### 4. Frontend Setup
```powershell
cd frontend
npm install
```

---

## Running the Application Locally

### Quick Start (Windows)
Double-click or run:
```powershell
.\START_WEBSITE.bat
```
Stop servers with:
```powershell
.\STOP_WEBSITE.bat
```

### Manual Startup (Two Terminals)

**Terminal 1 — Backend (http://127.0.0.1:8000):**
```powershell
cd backend
.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

**Terminal 2 — Frontend (http://localhost:5173):**
```powershell
cd frontend
npm run dev
```

Interactive OpenAPI documentation is available at `http://127.0.0.1:8000/docs`.

---

## Demo Mode & Test Credentials

- **Demo Analyst Account**: `demo@truthtrack.local` / `TruthTrack2026!`
- **Demo / Local Corpus Mode**: When external API keys are not set, TruthTrack clearly labels itself as running in Demo/Local Mode and checks claims against curated primary institutional records (UN DESA, WHO, CDC, NASA, WMO, IPCC, IEA, IMF, World Bank, UNESCO, Stanford HAI). Claims outside the corpus honestly return `INSUFFICIENT EVIDENCE` rather than guessing.

---

## Testing Commands

### Backend (Pytest)
```powershell
cd backend
.venv\Scripts\python.exe -m pytest -v
```

### Frontend (Vitest + TypeScript + Production Build)
```powershell
cd frontend
npm test
npm run typecheck
npm run build
```

---

## Known Limitations

- **Live Web-Scale Fact-Checking**: Requires configuring `GOOGLE_FACTCHECK_API_KEY`, `SEARCH_API_KEY` + `SEARCH_API_ENGINE_ID`, `NEWS_API_KEY`, and/or `LLM_API_KEY` in `.env`. Without them, verification uses the curated local primary-source corpus.
- **JavaScript-Rendered Paywalls**: Fetching URLs that require client-side JavaScript rendering or logins is not supported by static HTTP extraction; in those cases TruthTrack explains the retrieval failure and prompts the user to paste the article text or upload a PDF/TXT file.
- **Scanned Image PDFs**: PDF extraction uses `PyMuPDF` text extraction; image-only scanned PDFs without embedded text require OCR or pasting text directly.
