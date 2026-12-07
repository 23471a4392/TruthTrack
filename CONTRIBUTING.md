# Contributing to TruthTrack

Thank you for contributing to **TruthTrack** ("Question Every Claim. Discover the Truth.").

## Workflow Standards

1. **Branching**: Create a dedicated feature branch from `main` using descriptive prefixes (`feat/`, `fix/`, `perf/`, `test/`, `docs/`, `ci/`).
2. **Commits**: Write clear, single-purpose Conventional Commits (`feat(scope): ...`, `fix(scope): ...`, `test(scope): ...`).
3. **Pull Requests**: Target `main`, describe what changed and why, and confirm all automated tests pass before merging.

## Local Verification Commands

```powershell
# Backend tests
cd backend
.\.venv\Scripts\python.exe -m pytest -v

# Frontend tests, typecheck & production build
cd frontend
npm test
npm run typecheck
npm run build
```

## Verification Principles

- Never fabricate evidence URLs, citations, or verification verdicts.
- Distinguish editorial transparency indicators from factual claim truthfulness.
- Maintain strict per-user authorization and SSRF protections on all endpoints.
