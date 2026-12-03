from app.services.credibility_analysis.analyzer import classify_domain_tier


def test_classify_domain_tier_distinguishes_institutional_and_general_sources():
    assert classify_domain_tier("www.nasa.gov") == "primary_institution"
    assert classify_domain_tier("who.int") == "primary_institution"
    assert classify_domain_tier("reuters.com") == "established_publisher"
    assert classify_domain_tier("random-blog.example.com") == "general_web"
    assert classify_domain_tier("direct-text") == "user_submitted"
    assert classify_domain_tier(None) == "user_submitted"
