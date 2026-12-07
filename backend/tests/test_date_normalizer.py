from app.services.article_extraction.date_normalizer import normalize_pub_date


def test_normalize_pub_date_parses_multiple_formats():
    assert normalize_pub_date("2025-01-14T12:30:00Z") == "2025-01-14"
    assert normalize_pub_date("Mon, 15 Jan 2024 10:00:00 GMT") == "2024-01-15"
    assert normalize_pub_date("April 24, 2023") == "2023-04-24"
    assert normalize_pub_date("24 Apr 2023") == "2023-04-24"
    assert normalize_pub_date("not-a-date") is None
    assert normalize_pub_date("") is None
