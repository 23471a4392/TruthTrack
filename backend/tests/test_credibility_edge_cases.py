from app.services.credibility_analysis.analyzer import analyze_article_credibility


def test_credibility_penalizes_sensational_anonymous_articles_vs_cited_reports():
    low = analyze_article_credibility(
        title="SHOCKING HOAX EXPOSED!!",
        cleaned_text="UNBELIEVABLE SCAM! Everything is fake and they don't want you to know!!",
        author=None,
        domain="direct-text",
        published_at=None,
    )
    high = analyze_article_credibility(
        title="World Meteorological Organization Confirms 2024 Temperature Data",
        cleaned_text="According to the World Meteorological Organization and NASA data published in 2024, global temperatures reached 1.55C.",
        author="Elena Vance",
        domain="reuters.com",
        published_at="2025-01-10",
    )
    assert high.overall_score > low.overall_score
    assert low.sensationalism_score > high.sensationalism_score
    assert high.author_availability is True
    assert low.author_availability is False
