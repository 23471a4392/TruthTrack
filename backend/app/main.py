from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.routes_articles import router as articles_router
from app.api.routes_auth import router as auth_router
from app.api.routes_dashboard import router as dashboard_router
from app.core.config import get_settings
from app.database.init_db import init_database
from app.database.session import get_db

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("truthtrack")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing TruthTrack database and seed corpus...")
    init_database()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="TruthTrack API",
        description="AI-Powered News Verification & Fact-Checking Platform REST API",
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type"],
    )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        logger.exception("Unhandled error on %s %s", request.method, request.url.path)
        return JSONResponse(
            status_code=500,
            content={"detail": "An unexpected internal error occurred. Please try again."},
        )

    @app.get("/health")
    def health_check():
        return {"status": "ok", "service": "TruthTrack", "demo_mode": settings.provider_status()["demo_mode"]}

    @app.get("/ready")
    def readiness_check(db: Session = Depends(get_db)):
        try:
            db.execute(text("SELECT 1"))
            return {"status": "ready", "database": "connected"}
        except Exception:
            return JSONResponse(status_code=503, content={"status": "unavailable", "database": "error"})

    app.include_router(auth_router, prefix="/api/v1")
    app.include_router(articles_router, prefix="/api/v1")
    app.include_router(dashboard_router, prefix="/api/v1")
    return app


app = create_app()
