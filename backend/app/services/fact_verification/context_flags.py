from __future__ import annotations

import re
from typing import List

RELATIVE_STATS_RE = re.compile(r"\b(?:doubled|tripled|halved|skyrocketed|plummeted|surged by \d+%|up \d+%|record high|all-time high)\b", re.I)
TIMEFRAME_RE = re.compile(r"\b(?:since \d{4}|in \d{4}|between \d{4} and \d{4}|year-over-year|annual|monthly|quarter)\b", re.I)


def detect_missing_context_flags(claim_text: str) -> List[str]:
    """Identify potential missing baseline, denominator, or timeframe cues in statistical assertions."""
    text = claim_text or ""
    flags: List[str] = []
    if RELATIVE_STATS_RE.search(text) and not TIMEFRAME_RE.search(text):
        flags.append("Relative change or record claim lacks an explicit baseline timeframe.")
    if "%" in text and not re.search(r"\b(?:of|among|from|compared to|baseline|total)\b", text, re.I):
        flags.append("Percentage figure may omit denominator or comparison baseline.")
    return flags
