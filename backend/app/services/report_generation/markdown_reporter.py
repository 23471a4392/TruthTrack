from __future__ import annotations

from typing import Any, Dict


def build_markdown_report(report_data: Dict[str, Any]) -> str:
    """Render a TruthTrack fact-check dossier as structured editorial Markdown."""
    art = report_data.get("article", {})
    cred = report_data.get("credibility_assessment", {})
    lines = [
        f"# TruthTrack Fact-Check Dossier: {art.get('title', 'Untitled')}",
        "",
        f"- **Generated:** {report_data.get('generated_at', '')}",
        f"- **Category:** {art.get('primary_category', 'General')}",
        f"- **Source / Domain:** {art.get('domain') or 'Unspecified'}",
        f"- **Author:** {art.get('author') or 'Unspecified'}",
        "",
        "## Article Summary",
        art.get("summary") or "No summary recorded.",
        "",
        "## Editorial Transparency Assessment",
        f"- **Score:** {cred.get('overall_score', 'N/A')}/100 ({cred.get('rating_label', 'N/A')})",
        f"- **Note:** {cred.get('assessment_summary', '')}",
        "",
        f"## Extracted Claims & Verdicts ({len(report_data.get('claims', []))})",
        "",
    ]
    for c in report_data.get("claims", []):
        lines.extend(
            [
                f"### {c.get('claim_code', 'CLM')} — `{c.get('verdict', 'UNVERIFIED')}`",
                f"**Claim:** {c.get('simplified_claim', '')}",
                f"**Confidence:** {str(c.get('confidence_level', 'low')).upper()} ({int(float(c.get('confidence_score', 0)) * 100)}%)",
                f"**Reasoning:** {c.get('explanation', '')}",
            ]
        )
        if c.get("missing_context"):
            lines.append(f"**Missing Context:** {c['missing_context']}")
        for ev in c.get("supporting_evidence", [])[:3]:
            lines.append(f"- Supporting ({ev['publisher']}): [{ev['title']}]({ev['url']})")
        for ev in c.get("contradicting_evidence", [])[:3]:
            lines.append(f"- Contradicting ({ev['publisher']}): [{ev['title']}]({ev['url']})")
        if c.get("limitations"):
            lines.append(f"_Limitations: {c['limitations']}_")
        lines.append("")
    return "\n".join(lines)
