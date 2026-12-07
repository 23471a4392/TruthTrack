from app.schemas.schemas import CLAIM_CATEGORIES


def test_system_version_readiness_and_categories_endpoints(client):
    ver = client.get("/api/v1/system/version")
    assert ver.status_code == 200
    assert ver.json()["app_name"] == "TruthTrack"
    assert ver.json()["database_dialect"] in {"sqlite", "postgresql"}

    ready = client.get("/api/v1/system/readiness")
    assert ready.status_code == 200
    assert ready.json()["status"] == "ready"

    cats = client.get("/api/v1/claims/categories")
    assert cats.status_code == 200
    assert [c["name"] for c in cats.json()["categories"]] == CLAIM_CATEGORIES
