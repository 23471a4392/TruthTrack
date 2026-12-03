import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

os.environ["APP_ENV"] = "test"
os.environ["DEMO_MODE"] = "true"
os.environ["DATABASE_URL"] = f"sqlite:///{(BACKEND_DIR / 'test_truthtrack.db').as_posix()}"

from app.core.config import get_settings  # noqa: E402

get_settings.cache_clear()

from app.database.init_db import seed_database  # noqa: E402
from app.database.session import Base, SessionLocal, engine  # noqa: E402
from app.main import create_app  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    db_file = BACKEND_DIR / "test_truthtrack.db"
    if db_file.exists():
        db_file.unlink()
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield
    engine.dispose()
    if db_file.exists():
        db_file.unlink()


@pytest.fixture()
def client():
    app = create_app()
    with TestClient(app) as c:
        yield c
