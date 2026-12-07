from types import SimpleNamespace
from app.services.fact_verification.verifier import answer_claim_followup


def _make_match(stance="supporting", publisher="UN DESA"):
    return SimpleNamespace(
        stance=stance,
        excerpt="India surpassed China in 2023.",
        source=SimpleNamespace(
            publisher=publisher,
            published_at="2023-04-24",
            url="https://www.un.org/en/desa",
        ),
    )


def test_answer_claim_followup_routes_intents_honestly():
    matches = [_make_match()]
    ans_why, is_demo = answer_claim_followup("India claim", "TRUE", "UN data confirms.", "Delayed census.", "Demo mode.", matches, "Why is this true?")
    assert is_demo is True
    assert "TRUE" in ans_why and "Delayed census" in ans_why

    ans_src, _ = answer_claim_followup("India claim", "TRUE", "UN data confirms.", "", "Demo mode.", matches, "Which source published this?")
    assert "UN DESA" in ans_src

    ans_empty, _ = answer_claim_followup("Unknown", "INSUFFICIENT EVIDENCE", "None", "", "No sources.", [], "Why?")
    assert "INSUFFICIENT EVIDENCE" in ans_empty
