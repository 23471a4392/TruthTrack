from app.services.fact_verification.verifier import verify_claim_against_evidence


def test_extended_primary_corpus_verifies_exoplanet_and_ev_claims():
    exo = verify_claim_against_evidence("More than 5,600 exoplanets have been confirmed by NASA observatories.")
    assert exo.verdict in {"TRUE", "MOSTLY TRUE"}
    assert any(e.domain == "nasa.gov" for e in exo.evidence)

    ev = verify_claim_against_evidence("Electric car sales neared 14 million in 2023 according to IEA.")
    assert ev.verdict in {"TRUE", "MOSTLY TRUE"}
    assert any(e.domain == "iea.org" for e in ev.evidence)
