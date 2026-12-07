from __future__ import annotations

from typing import Optional
from app.services.credibility_analysis.analyzer import KNOWN_TRANSPARENT_DOMAINS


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
