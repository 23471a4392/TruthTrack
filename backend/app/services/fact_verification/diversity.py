from __future__ import annotations

from typing import Iterable, Mapping


def compute_source_diversity(sources: Iterable[Mapping[str, object]]) -> dict:
    """Measure unique independent domain diversity and primary-source share."""
    items = list(sources)
    if not items:
        return {"total_sources": 0, "unique_domains": 0, "primary_ratio": 0.0, "diversity_rating": "none"}

    independent_domains = {
        str(s.get("domain", "")).lower().strip()
        for s in items
        if s.get("is_independent", True) and s.get("domain")
    }
    primary_cnt = sum(1 for s in items if s.get("source_tier") in {"primary", "factcheck"})
    ratio = round(primary_cnt / len(items), 2)

    if len(independent_domains) >= 3 and ratio >= 0.5:
        rating = "high"
    elif len(independent_domains) >= 2:
        rating = "moderate"
    else:
        rating = "low"

    return {
        "total_sources": len(items),
        "unique_domains": len(independent_domains),
        "primary_ratio": ratio,
        "diversity_rating": rating,
    }
