from __future__ import annotations

from datetime import date
from typing import Optional

from app.services.article_extraction.date_normalizer import normalize_pub_date


def compare_claim_evidence_dates(
    claim_date_raw: Optional[str],
    evidence_date_raw: Optional[str],
    stale_after_days: int = 1095,
) -> dict:
    """Compare claim timeframe against evidence publication date to flag stale or post-dated evidence."""
    c_iso = normalize_pub_date(claim_date_raw)
    e_iso = normalize_pub_date(evidence_date_raw)
    if not e_iso:
        return {"status": "undated_evidence", "delta_days": None, "note": "Evidence source lacks a publication date."}
    if not c_iso:
        return {"status": "evidence_dated_only", "delta_days": None, "note": f"Evidence published on {e_iso}."}

    d_claim = date.fromisoformat(c_iso)
    d_ev = date.fromisoformat(e_iso)
    delta = (d_ev - d_claim).days

    if delta < -stale_after_days:
        return {"status": "potentially_stale", "delta_days": delta, "note": f"Evidence ({e_iso}) predates claim date ({c_iso}) by >3 years."}
    if delta < 0:
        return {"status": "prior_context", "delta_days": delta, "note": f"Evidence ({e_iso}) published before claim reference ({c_iso})."}
    return {"status": "timely", "delta_days": delta, "note": f"Evidence ({e_iso}) is contemporaneous or newer than claim ({c_iso})."}
