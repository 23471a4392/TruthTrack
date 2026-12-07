from app.services.credibility_analysis.domain_tier import classify_domain_tier


def test_classify_domain_tier_module():
    assert classify_domain_tier("www.nasa.gov") == "primary_institution"
    assert classify_domain_tier("reuters.com") == "established_publisher"
    assert classify_domain_tier("blog.example.org") == "general_web"
    assert classify_domain_tier("uploaded-pdf") == "user_submitted"
