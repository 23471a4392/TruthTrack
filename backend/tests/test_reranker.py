from app.services.claim_extraction.extractor import ExtractedClaimItem
from app.services.claim_extraction.reranker import rerank_claims_by_importance


def test_rerank_claims_by_importance_orders_statistical_high_claims_first():
    low = ExtractedClaimItem("Low", "Low", "Politics", "low", 0.4, True, False)
    high = ExtractedClaimItem("High", "High", "Economy", "high", 0.9, True, True)
    ranked = rerank_claims_by_importance([low, high])
    assert ranked[0].simplified_claim == "High"
    assert ranked[0].position_index == 0
    assert ranked[1].position_index == 1
