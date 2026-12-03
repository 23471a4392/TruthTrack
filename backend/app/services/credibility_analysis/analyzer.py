from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

SENSATIONAL_WORDS = {
    "shocking",
    "bombshell",
    "miracle",
    "hoax",
    "exposed",
    "scam",
    "unbelievable",
    "secretly",
    "cover-up",
    "catastrophic",
    "destroy",
    "panic",
    "urgent warning",
    "they don't want you to know",
    "100% proven",
    "guaranteed cure",
}

KNOWN_TRANSPARENT_DOMAINS = {
    "reuters.com",
    "apnews.com",
    "bbc.com",
    "bbc.co.uk",
    "nature.com",
    "science.org",
    "who.int",
    "un.org",
    "nasa.gov",
    "ipcc.ch",
    "worldbank.org",
    "imf.org",
    "oecd.org",
    "cdc.gov",
    "nih.gov",
    "thehindu.com",
    "indianexpress.com",
    "nytimes.com",
    "economist.com",
    "ft.com",
}


@dataclass
class CredibilityAssessment:
    overall_score: float
    rating_label: str
    publisher_transparency: float
    author_availability: bool
    citation_density: float
    sensationalism_score: float
    headline_consistency: float
    publication_date_present: bool
    documentation_present: bool
    indicators: List[Dict[str, Any]]
    assessment_summary: str


def classify_domain_tier(domain: Optional[str]) -> str:
    """Classify publisher domain provenance (distinct from factual claim verification)."""
    clean = (domain or "").lower().strip().lstrip("www.")
    if not clean or clean in {"direct-text", "uploaded-pdf", "uploaded-txt", "standalone-claim"}:
        return "user_submitted"
    if clean.endswith((".gov", ".edu", ".int")) or clean in {"un.org", "who.int", "ipcc.ch", "worldbank.org", "imf.org", "oecd.org"}:
        return "primary_institution"
    if clean in KNOWN_TRANSPARENT_DOMAINS:
        return "established_publisher"
    return "general_web"


def analyze_article_credibility(
    title: str,
    cleaned_text: str,
    author: Optional[str],
    domain: Optional[str],
    published_at: Optional[str],
) -> CredibilityAssessment:
    lower_text = cleaned_text.lower()
    lower_title = title.lower()
    word_count = max(len(cleaned_text.split()), 1)

    author_ok = bool(author and len(author.strip()) >= 2)
    date_ok = bool(published_at and len(published_at.strip()) >= 4)

    # Publisher transparency (never treated as proof of claim truthfulness)
    clean_domain = (domain or "").lower().strip()
    if clean_domain in KNOWN_TRANSPARENT_DOMAINS:
        pub_transparency = 88.0
    elif clean_domain and "." in clean_domain and clean_domain not in {"direct-text", "uploaded-pdf", "uploaded-txt"}:
        pub_transparency = 64.0
    else:
        pub_transparency = 42.0

    # Citation / documentation signals
    citation_matches = len(
        re.findall(
            r"\b(?:according to|reported by|published in|data from|study by|researchers at|report by|ministry of|department of|united nations|who|nasa|world bank|imf|oecd|ipcc)\b|https?://",
            lower_text,
        )
    )
    citation_density = min(round((citation_matches / max(word_count / 120, 1.0)) * 35.0, 1), 100.0)
    documentation_present = citation_matches >= 2

    # Sensationalism detection (0 = calm neutral journalism, 100 = highly sensational/manipulative)
    exclamations = title.count("!") * 2 + cleaned_text.count("!")
    all_caps_words = len(re.findall(r"\b[A-Z]{4,}\b", title + " " + cleaned_text[:1200]))
    sensational_hits = sum(1 for phrase in SENSATIONAL_WORDS if phrase in lower_title or phrase in lower_text)
    raw_sensational = exclamations * 6.0 + max(0, all_caps_words - 3) * 3.5 + sensational_hits * 14.0
    sensationalism_score = min(round(raw_sensational, 1), 100.0)

    # Headline vs body consistency
    title_tokens = {w for w in re.findall(r"\b[a-z]{4,}\b", lower_title)}
    body_tokens = {w for w in re.findall(r"\b[a-z]{4,}\b", lower_text)}
    if title_tokens:
        overlap = len(title_tokens & body_tokens) / len(title_tokens)
        headline_consistency = round(min(max(overlap * 100.0, 20.0), 100.0), 1)
    else:
        headline_consistency = 70.0

    overall = (
        pub_transparency * 0.24
        + (100.0 if author_ok else 35.0) * 0.14
        + (100.0 if date_ok else 35.0) * 0.12
        + citation_density * 0.22
        + headline_consistency * 0.14
        + (100.0 - sensationalism_score) * 0.14
    )
    overall = round(min(max(overall, 10.0), 98.0), 1)

    if overall >= 78:
        rating_label = "High Transparency"
    elif overall >= 58:
        rating_label = "Moderate Transparency"
    elif overall >= 40:
        rating_label = "Limited Transparency"
    else:
        rating_label = "Low Transparency / Caution"

    indicators = [
        {
            "key": "publisher_transparency",
            "label": "Publisher Transparency",
            "status": "good" if pub_transparency >= 70 else ("warn" if pub_transparency >= 50 else "low"),
            "detail": f"Domain '{clean_domain or 'unspecified'}' transparency score {pub_transparency:.0f}/100.",
        },
        {
            "key": "author_availability",
            "label": "Author Attribution",
            "status": "good" if author_ok else "warn",
            "detail": f"Attributed to {author}" if author_ok else "No named author metadata found.",
        },
        {
            "key": "publication_date",
            "label": "Publication Date",
            "status": "good" if date_ok else "warn",
            "detail": f"Published/dated: {published_at}" if date_ok else "Publication date was not provided or detected.",
        },
        {
            "key": "citations",
            "label": "Source Citations & Documentation",
            "status": "good" if documentation_present else "low",
            "detail": f"Detected {citation_matches} explicit institutional or documentary attribution cue(s).",
        },
        {
            "key": "sensationalism",
            "label": "Tone & Sensationalism",
            "status": "good" if sensationalism_score < 25 else ("warn" if sensationalism_score < 55 else "low"),
            "detail": f"Sensational/manipulative language index: {sensationalism_score:.0f}/100 (lower is calmer).",
        },
        {
            "key": "headline_consistency",
            "label": "Headline–Body Consistency",
            "status": "good" if headline_consistency >= 65 else "warn",
            "detail": f"Key-term alignment between headline and body is {headline_consistency:.0f}%.",
        },
    ]

    summary = (
        f"Editorial quality indicator: {rating_label} ({overall:.1f}/100). "
        "Note: Article-level source transparency and tone are distinct from the factual truth of individual claims, "
        "which are verified independently against primary evidence."
    )

    return CredibilityAssessment(
        overall_score=overall,
        rating_label=rating_label,
        publisher_transparency=pub_transparency,
        author_availability=author_ok,
        citation_density=citation_density,
        sensationalism_score=sensationalism_score,
        headline_consistency=headline_consistency,
        publication_date_present=date_ok,
        documentation_present=documentation_present,
        indicators=indicators,
        assessment_summary=summary,
    )
