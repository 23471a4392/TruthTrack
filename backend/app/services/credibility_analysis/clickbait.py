from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List

CLICKBAIT_PHRASES = (
    "you won't believe",
    "what happens next",
    "shocking truth",
    "they don't want you to know",
    "secret cure",
    "doctors hate",
    "number 1 reason",
    "mind-blowing",
)


@dataclass
class ClickbaitReport:
    score: float
    flags: List[str]
    is_sensational: bool


def detect_clickbait_signals(headline: str) -> ClickbaitReport:
    """Evaluate headline sensationalism independently of factual accuracy."""
    h = (headline or "").strip()
    if not h:
        return ClickbaitReport(score=0.0, flags=[], is_sensational=False)

    flags: List[str] = []
    score = 0.0

    exclamations = h.count("!")
    if exclamations >= 1:
        score += min(30.0, exclamations * 15.0)
        flags.append(f"Contains {exclamations} exclamation mark(s)")

    all_caps = re.findall(r"\b[A-Z]{4,}\b", h)
    if all_caps:
        score += min(35.0, len(all_caps) * 15.0)
        flags.append(f"ALL-CAPS emphasis: {', '.join(all_caps[:3])}")

    lower = h.lower()
    matched_phrases = [p for p in CLICKBAIT_PHRASES if p in lower]
    if matched_phrases:
        score += min(50.0, len(matched_phrases) * 25.0)
        flags.append(f"Sensational phrasing: {', '.join(matched_phrases)}")

    capped = min(round(score, 1), 100.0)
    return ClickbaitReport(score=capped, flags=flags, is_sensational=capped >= 35.0)
