from __future__ import annotations

from typing import List
from app.services.claim_extraction.extractor import ExtractedClaimItem


def rerank_claims_by_importance(claims: List[ExtractedClaimItem]) -> List[ExtractedClaimItem]:
    """Sort extracted claims by importance score, statistical presence, and entity density."""
    ranked = sorted(
        claims,
        key=lambda c: (c.importance_score, int(c.has_statistics), len(c.entities)),
        reverse=True,
    )
    for idx, item in enumerate(ranked):
        item.position_index = idx
    return ranked
