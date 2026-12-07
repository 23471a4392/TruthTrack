from app.services.report_generation.reporter import build_pdf_report


def test_build_pdf_report_escapes_xml_and_handles_empty_claims():
    pdf_empty = build_pdf_report(
        {
            "generated_at": "2026-12-07T00:00:00Z",
            "article": {"title": "R&D <Budget> & 'Quotes'", "primary_category": "Economy", "summary": "A < B & C > D"},
            "credibility_assessment": {"overall_score": None},
            "claims": [],
        }
    )
    assert pdf_empty.startswith(b"%PDF")
    assert len(pdf_empty) > 800
