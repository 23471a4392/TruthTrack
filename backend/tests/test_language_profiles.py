from app.services.article_extraction.language_profiles import detect_extended_language


def test_detect_extended_language_supports_portuguese_italian_and_hindi():
    assert detect_extended_language("Os dados para uma análise mais precisa não mudam com o tempo.") == "pt"
    assert detect_extended_language("I ricercatori sono per una nuova verifica della temperatura anche oggi.") == "it"
    assert detect_extended_language("यह एक महत्वपूर्ण तथ्य जांच रिपोर्ट है।") == "hi"
