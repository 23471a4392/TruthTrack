from app.services.article_extraction.metrics import compute_text_metrics


def test_compute_text_metrics_calculates_reading_time():
    assert compute_text_metrics("")["reading_time_minutes"] == 0
    sample = "Global temperatures hit a record in 2024. Scientists published findings in Nature. " * 20
    m = compute_text_metrics(sample)
    assert m["word_count"] == 240
    assert m["sentence_count"] == 40
    assert m["reading_time_minutes"] == 2
