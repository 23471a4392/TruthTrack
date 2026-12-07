from app.services.article_extraction.readability import compute_readability_metrics


def test_compute_readability_metrics_classifies_editorial_text():
    empty = compute_readability_metrics("")
    assert empty.complexity_band == "empty"

    tech = compute_readability_metrics("Epidemiological investigations demonstrate immunization effectiveness consistently across populations.")
    assert tech.word_count == 8
    assert tech.lexical_diversity == 1.0
    assert tech.complexity_band == "technical"
