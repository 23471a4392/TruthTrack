from app.services.report_generation.markdown_reporter import build_markdown_report


def test_build_markdown_report_renders_claims_and_sources():
    md = build_markdown_report(
        {
            "generated_at": "2026-12-07T00:00:00Z",
            "article": {"title": "Climate Update", "primary_category": "Environment", "domain": "nasa.gov", "summary": "Summary."},
            "credibility_assessment": {"overall_score": 90.0, "rating_label": "High Transparency", "assessment_summary": "Editorial note."},
            "claims": [
                {
                    "claim_code": "CLM-01",
                    "verdict": "TRUE",
                    "simplified_claim": "2023 was the warmest year on record at the time.",
                    "confidence_level": "high",
                    "confidence_score": 0.9,
                    "explanation": "NASA GISS records confirm.",
                    "supporting_evidence": [{"publisher": "NASA", "title": "GISS Report", "url": "https://climate.nasa.gov"}],
                    "contradicting_evidence": [],
                    "limitations": "Demo mode.",
                }
            ],
        }
    )
    assert "# TruthTrack Fact-Check Dossier: Climate Update" in md
    assert "### CLM-01 — `TRUE`" in md
    assert "[GISS Report](https://climate.nasa.gov)" in md
