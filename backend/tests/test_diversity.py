from app.services.fact_verification.diversity import compute_source_diversity


def test_compute_source_diversity_prevents_echo_chamber_inflation():
    echo = [
        {"domain": "same-site.com", "source_tier": "secondary", "is_independent": True},
        {"domain": "same-site.com", "source_tier": "secondary", "is_independent": True},
    ]
    assert compute_source_diversity(echo)["diversity_rating"] == "low"

    diverse = [
        {"domain": "who.int", "source_tier": "primary", "is_independent": True},
        {"domain": "cdc.gov", "source_tier": "primary", "is_independent": True},
        {"domain": "reuters.com", "source_tier": "secondary", "is_independent": True},
    ]
    res = compute_source_diversity(diverse)
    assert res["diversity_rating"] == "high"
    assert res["unique_domains"] == 3
