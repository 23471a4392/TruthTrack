from app.schemas.schemas import CLAIM_CATEGORIES


def test_corpus_sources_claims_search_and_explorer_categories(client):
    src = client.get("/api/v1/sources?tier=primary")
    assert src.status_code == 200
    assert src.json()["total"] >= 1
    assert all(s["source_tier"] == "primary" for s in src.json()["sources"])

    search = client.get("/api/v1/claims/search?q=India")
    assert search.status_code == 200
    assert search.json()["total"] >= 1

    cats = client.get("/api/v1/explorer/categories")
    assert cats.status_code == 200
    assert len(cats.json()["categories"]) == len(CLAIM_CATEGORIES)
