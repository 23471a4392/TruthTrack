import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.database.session import SessionLocal  # noqa: E402
from scripts.db_inspect import collect_db_counts  # noqa: E402


def test_collect_db_counts_returns_integer_metrics():
    db = SessionLocal()
    try:
        counts = collect_db_counts(db)
    finally:
        db.close()
    assert counts["articles"] >= 4
    assert counts["claims"] >= 6
    assert counts["users"] >= 1
