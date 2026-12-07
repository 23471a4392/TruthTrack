# TruthTrack Production Deployment Checklist

- [ ] Replace SQLite `DATABASE_URL` with managed PostgreSQL (`postgresql+psycopg://...`) and execute `alembic upgrade head`.
- [ ] Generate a cryptographically random 64+ character `SECRET_KEY` and set `APP_ENV=production` and `DEBUG=false`.
- [ ] Configure strict `CORS_ORIGINS` (never `*` with credentials) behind TLS termination.
- [ ] Provision external verification keys (`GOOGLE_FACTCHECK_API_KEY`, `SEARCH_API_KEY`, `SEARCH_API_ENGINE_ID`, `NEWS_API_KEY`, `LLM_API_KEY`) to exit Demo/Local Mode.
- [ ] Back `TokenBlacklist` and `SlidingWindowRateLimiter` with Redis when scaling across multiple worker processes.
- [ ] Verify `/health` and `/ready` endpoints in container orchestration readiness probes.
