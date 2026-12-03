from app.schemas.schemas import CLAIM_CATEGORIES


def test_explorer_categories_returns_all_11_categories(client):
    res = client.get("/api/v1/explorer/categories")
    assert res.status_code == 200
    cats = res.json()["categories"]
    assert len(cats) == len(CLAIM_CATEGORIES)
    names = [c["category"] for c in cats]
    assert names == CLAIM_CATEGORIES
    assert sum(c["claims_count"] for c in cats) >= 6
