from app.services.claim_extraction.attribution import extract_attributed_speakers


def test_extract_attributed_speakers_identifies_institutions_and_people():
    text = "According to World Health Organization, cases fell. Dr. Elena Vance confirmed the trend."
    speakers = extract_attributed_speakers(text)
    assert "World Health Organization" in speakers
    assert "Elena Vance" in speakers or "Dr. Elena Vance" in speakers
