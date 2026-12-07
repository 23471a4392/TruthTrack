from __future__ import annotations

import platform
from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.database.session import engine, get_db
from app.schemas.schemas import CLAIM_CATEGORIES

router = APIRouter(tags=["System & Reference"])

CATEGORY_DESCRIPTIONS = {
    "Politics": "Elections, legislation, governance, and public policy claims.",
    "Economy": "Macroeconomic indicators, inflation, GDP, trade, and fiscal policy.",
    "Health": "Clinical guidance, epidemiology, pharmaceuticals, and public health.",
    "Science": "Peer-reviewed research, physics, biology, and space observations.",
    "Technology": "AI systems, computing infrastructure, cybersecurity, and telecom.",
    "Environment": "Climate telemetry, greenhouse emissions, energy transition, and ecology.",
    "Sports": "Athletic records, competitions, leagues, and governing body rulings.",
    "Education": "Literacy, school enrollment, university metrics, and academic policy.",
    "Crime": "Judicial proceedings, law enforcement statistics, and legal rulings.",
    "International Affairs": "Treaties, diplomacy, sanctions, and multilateral organizations.",
    "Social Issues": "Demographics, poverty, housing, labor, and civil rights indicators.",
}


@router.get("/system/version")
def get_system_version():
    settings = get_settings()
    return {
        "app_name": settings.APP_NAME,
        "version": "1.0.0",
        "environment": settings.APP_ENV,
        "database_dialect": engine.dialect.name,
        "python_version": platform.python_version(),
        "demo_mode": settings.provider_status()["demo_mode"],
    }


@router.get("/system/readiness")
def get_system_readiness(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ready", "database": "connected"}
    except Exception:
        return JSONResponse(status_code=503, content={"status": "unavailable", "database": "error"})


@router.get("/claims/categories")
def list_claim_categories():
    return {
        "categories": [
            {"name": name, "description": CATEGORY_DESCRIPTIONS.get(name, "")}
            for name in CLAIM_CATEGORIES
        ]
    }
