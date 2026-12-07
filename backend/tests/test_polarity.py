from app.services.claim_extraction.polarity import detect_claim_polarity


def test_detect_claim_polarity_handles_affirmative_and_negative():
    assert detect_claim_polarity("India has the world's largest population.") == "affirmative"
    assert detect_claim_polarity("Antibiotics do not cure viral infections.") == "negative"
    assert detect_claim_polarity("Studies never found no link between them.") == "affirmative"
