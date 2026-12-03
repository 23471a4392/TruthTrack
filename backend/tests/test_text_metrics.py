from app.services.article_extraction.extractor import compute_text_metrics


def test_compute_text_metrics_empty_and_populated():
    empty = compute_text_metrics("")
    assert empty["word_count"] == 0
    assert empty["reading_time_minutes"] == 0

    sample = "Global temperatures hit a record in 2024. Scientists published findings in Nature. " * 20
    metrics = compute_text_metrics(sample)
    assert metrics["word_count"] == 240
    assert metrics["sentence_count"] == 40
    assert metrics["reading_time_minutes"] == 2
    assert metrics["avg_sentence_words"] > 0
