from app.services.fact_verification.date_comparator import compare_claim_evidence_dates


def test_compare_claim_evidence_dates_detects_timely_and_stale():
    timely = compare_claim_evidence_dates("2024-01-01", "2024-06-15")
    assert timely["status"] == "timely"
    assert timely["delta_days"] > 0

    stale = compare_claim_evidence_dates("2025-01-01", "2020-01-01")
    assert stale["status"] == "potentially_stale"

    undated = compare_claim_evidence_dates("2024-01-01", None)
    assert undated["status"] == "undated_evidence"
