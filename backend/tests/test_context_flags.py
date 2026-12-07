from app.services.fact_verification.context_flags import detect_missing_context_flags


def test_detect_missing_context_flags_catches_unanchored_relative_claims():
    flags = detect_missing_context_flags("Solar installations doubled and prices jumped 40%!")
    assert len(flags) == 2

    anchored = detect_missing_context_flags("Solar capacity surged by 50% in 2023 compared to 2022 total.")
    assert anchored == []
