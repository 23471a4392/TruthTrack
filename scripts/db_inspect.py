from __future__ import annotations

import json
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1] / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.database.session import SessionLocal  # noqa: E402
from app.models.models import AnalysisHistory, Article, Claim, EvidenceSource, User, VerificationResult  # noqa: E402


def collect_db_counts(db) -> dict:
    return {
        "users": db.query(User).count(),
        "articles": db.query(Article).count(),
        "claims": db.query(Claim).count(),
        "verification_results": db.query(VerificationResult).count(),
        "evidence_sources": db.query(EvidenceSource).count(),
        "history_entries": db.query(AnalysisHistory).count(),
    }


if __name__ == "__main__":
    session = SessionLocal()
    try:
        print(json.dumps(collect_db_counts(session), indent=2))
    finally:
        session.close()
