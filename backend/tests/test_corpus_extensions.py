from app.integrations.corpus_extensions import ADDITIONAL_EVIDENCE_CORPUS


def test_additional_evidence_corpus_entries_have_valid_primary_domains():
    assert len(ADDITIONAL_EVIDENCE_CORPUS) == 6
    for entry in ADDITIONAL_EVIDENCE_CORPUS:
        assert entry["url"].startswith("https://")
        assert entry["source_tier"] == "primary"
        assert entry["credibility_score"] >= 0.9
        assert len(entry["keywords"]) >= 4
