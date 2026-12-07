from app.services.credibility_analysis.clickbait import detect_clickbait_signals


def test_detect_clickbait_signals_flags_sensational_vs_neutral_headlines():
    neutral = detect_clickbait_signals("World Meteorological Organization Confirms 2024 Temperature Data")
    assert neutral.is_sensational is False
    assert neutral.score == 0.0

    sensational = detect_clickbait_signals("SHOCKING TRUTH they don't want you to know!!")
    assert sensational.is_sensational is True
    assert sensational.score >= 50.0
    assert len(sensational.flags) >= 2
