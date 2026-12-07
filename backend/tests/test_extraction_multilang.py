from app.services.article_extraction.extractor import extract_from_direct_text


def test_extract_from_direct_text_detects_extended_languages():
    pt_art = extract_from_direct_text(
        "Os dados econômicos para uma análise mais detalhada não mudaram em 2024 segundo relatórios oficiais."
    )
    assert pt_art.language == "pt"

    it_art = extract_from_direct_text(
        "I ricercatori sono per una nuova analisi della temperatura globale anche nel 2024."
    )
    assert it_art.language == "it"
