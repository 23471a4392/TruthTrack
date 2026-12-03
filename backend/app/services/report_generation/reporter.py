from __future__ import annotations

import csv
import io
from datetime import datetime, timezone
from typing import Any, Dict

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.models.models import Article


def build_json_report(article: Article) -> Dict[str, Any]:
    cred = article.credibility
    claims_payload = []
    for c in article.claims:
        vr = c.verification_result
        supporting = []
        contradicting = []
        neutral = []
        for m in c.evidence_matches:
            entry = {
                "title": m.source.title,
                "publisher": m.source.publisher,
                "url": m.source.url,
                "published_at": m.source.published_at,
                "source_tier": m.source.source_tier,
                "credibility_score": m.source.credibility_score,
                "relevance_score": m.relevance_score,
                "excerpt": m.excerpt,
                "rationale": m.rationale,
            }
            if m.stance == "supporting":
                supporting.append(entry)
            elif m.stance == "contradicting":
                contradicting.append(entry)
            else:
                neutral.append(entry)

        claims_payload.append(
            {
                "claim_code": c.claim_code,
                "original_text": c.original_text,
                "simplified_claim": c.simplified_claim,
                "category": c.category,
                "importance": c.importance,
                "numerical_values": c.numerical_values,
                "dates_mentioned": c.dates_mentioned,
                "verdict": vr.verdict if vr else "UNVERIFIED",
                "confidence_level": vr.confidence_level if vr else "low",
                "confidence_score": vr.confidence_score if vr else 0.0,
                "explanation": vr.explanation if vr else "Not yet verified.",
                "missing_context": vr.missing_context if vr else "",
                "limitations": vr.limitations if vr else "",
                "supporting_evidence": supporting,
                "contradicting_evidence": contradicting,
                "neutral_evidence": neutral,
            }
        )

    return {
        "platform": "TruthTrack — AI-Powered News Verification & Fact-Checking Platform",
        "tagline": "Question Every Claim. Discover the Truth.",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "article": {
            "id": article.id,
            "title": article.title,
            "author": article.author,
            "domain": article.domain,
            "source_url": article.source_url,
            "published_at": article.published_at,
            "language": article.language,
            "primary_category": article.primary_category,
            "word_count": article.word_count,
            "summary": article.summary,
            "is_demo_data": article.is_demo_data,
        },
        "credibility_assessment": {
            "overall_score": cred.overall_score if cred else None,
            "rating_label": cred.rating_label if cred else None,
            "publisher_transparency": cred.publisher_transparency if cred else None,
            "author_availability": cred.author_availability if cred else None,
            "citation_density": cred.citation_density if cred else None,
            "sensationalism_score": cred.sensationalism_score if cred else None,
            "headline_consistency": cred.headline_consistency if cred else None,
            "assessment_summary": cred.assessment_summary if cred else "",
        },
        "claims": claims_payload,
    }


def _esc(text: str) -> str:
    return (
        (text or "")
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def build_pdf_report(report_data: Dict[str, Any]) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        leftMargin=0.65 * inch,
        rightMargin=0.65 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch,
        title=f"TruthTrack Report - {report_data['article']['title'][:80]}",
    )

    styles = getSampleStyleSheet()
    forest = colors.HexColor("#1D4B3A")
    gold = colors.HexColor("#B18A48")
    charcoal = colors.HexColor("#202923")
    muted = colors.HexColor("#666B65")
    ivory = colors.HexColor("#F5F1E8")

    title_style = ParagraphStyle(
        "TTTitle",
        parent=styles["Heading1"],
        fontName="Times-Bold",
        fontSize=19,
        leading=23,
        textColor=forest,
        spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "TTSub",
        parent=styles["Normal"],
        fontSize=9,
        textColor=muted,
        spaceAfter=12,
    )
    h2_style = ParagraphStyle(
        "TTH2",
        parent=styles["Heading2"],
        fontName="Times-Bold",
        fontSize=13,
        textColor=forest,
        spaceBefore=12,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "TTBody",
        parent=styles["Normal"],
        fontSize=9.5,
        leading=13.5,
        textColor=charcoal,
        spaceAfter=5,
    )
    small_style = ParagraphStyle(
        "TTSmall",
        parent=styles["Normal"],
        fontSize=8.5,
        leading=12,
        textColor=muted,
        spaceAfter=4,
    )

    story = []
    art = report_data["article"]
    cred = report_data["credibility_assessment"]

    story.append(Paragraph("TRUTHTRACK EDITORIAL FACT-CHECK DOSSIER", ParagraphStyle("Brand", fontSize=8.5, textColor=gold, fontName="Helvetica-Bold")))
    story.append(Paragraph(_esc(art["title"]), title_style))
    story.append(
        Paragraph(
            f"Generated: {_esc(report_data['generated_at'][:19])} UTC | Source: {_esc(art.get('domain') or 'N/A')} | "
            f"Author: {_esc(art.get('author') or 'Unspecified')} | Category: {_esc(art['primary_category'])}",
            subtitle_style,
        )
    )

    if art.get("summary"):
        story.append(Paragraph("Article Summary", h2_style))
        story.append(Paragraph(_esc(art["summary"]), body_style))

    if cred.get("overall_score") is not None:
        story.append(Paragraph("Article Credibility & Transparency Assessment", h2_style))
        table_data = [
            ["Transparency Score", f"{cred['overall_score']}/100 ({cred['rating_label']})"],
            ["Publisher Transparency", f"{cred['publisher_transparency']}/100"],
            ["Citation Density", f"{cred['citation_density']}/100"],
            ["Sensationalism Index", f"{cred['sensationalism_score']}/100 (lower is calmer)"],
            ["Headline Consistency", f"{cred['headline_consistency']}%"],
        ]
        t = Table(table_data, colWidths=[2.3 * inch, 4.6 * inch])
        t.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (0, -1), ivory),
                    ("TEXTCOLOR", (0, 0), (-1, -1), charcoal),
                    ("FONTSIZE", (0, 0), (-1, -1), 9),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D8D3C8")),
                    ("PADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        story.append(t)
        story.append(Spacer(1, 6))
        story.append(Paragraph(_esc(cred.get("assessment_summary", "")), small_style))

    story.append(Paragraph(f"Extracted Claims & Verification Verdicts ({len(report_data['claims'])})", h2_style))
    if not report_data["claims"]:
        story.append(Paragraph("No factual claims were recorded for this analysis.", body_style))

    for c in report_data["claims"]:
        story.append(
            Paragraph(
                f"<b>{_esc(c['claim_code'])} — [{_esc(c['verdict'])}]</b> "
                f"(Category: {_esc(c['category'])} | Confidence: {_esc(c['confidence_level']).upper()})",
                ParagraphStyle("ClaimHead", parent=body_style, textColor=forest, spaceBefore=6),
            )
        )
        story.append(Paragraph(f"<i>Claim:</i> {_esc(c['simplified_claim'])}", body_style))
        story.append(Paragraph(f"<i>Reasoning:</i> {_esc(c['explanation'])}", body_style))
        if c.get("missing_context"):
            story.append(Paragraph(f"<i>Missing Context:</i> {_esc(c['missing_context'])}", small_style))

        for label, group in [("Supporting", c["supporting_evidence"]), ("Contradicting", c["contradicting_evidence"])]:
            for ev in group[:2]:
                story.append(
                    Paragraph(
                        f"&bull; <b>{label}:</b> {_esc(ev['publisher'])} ({_esc(ev.get('published_at') or 'undated')}) — "
                        f"{_esc(ev['excerpt'])} [{_esc(ev['url'])}]",
                        small_style,
                    )
                )

        if c.get("limitations"):
            story.append(Paragraph(f"<i>Limitations:</i> {_esc(c['limitations'])}", small_style))
        story.append(Spacer(1, 4))

    doc.build(story)
    return buffer.getvalue()


def build_csv_report(report_data: Dict[str, Any]) -> str:
    """Serialize extracted claims, verdicts, and source URLs into an audit-ready CSV string."""
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        [
            "Claim Code",
            "Category",
            "Importance",
            "Simplified Claim",
            "Verdict",
            "Confidence Level",
            "Confidence Score",
            "Supporting Sources",
            "Contradicting Sources",
            "Explanation",
            "Missing Context",
            "Limitations",
        ]
    )
    for claim in report_data.get("claims", []):
        sup = "; ".join(f"{e['publisher']} ({e['url']})" for e in claim.get("supporting_evidence", []))
        con = "; ".join(f"{e['publisher']} ({e['url']})" for e in claim.get("contradicting_evidence", []))
        writer.writerow(
            [
                claim.get("claim_code", ""),
                claim.get("category", ""),
                claim.get("importance", ""),
                claim.get("simplified_claim", ""),
                claim.get("verdict", ""),
                claim.get("confidence_level", ""),
                claim.get("confidence_score", ""),
                sup,
                con,
                claim.get("explanation", ""),
                claim.get("missing_context", ""),
                claim.get("limitations", ""),
            ]
        )
    return output.getvalue()
