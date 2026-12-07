from __future__ import annotations

import re

NEGATION_WORDS = {
    "no", "not", "never", "none", "neither", "nor", "nothing", "nowhere",
    "cannot", "can't", "won't", "don't", "doesn't", "didn't", "isn't", "aren't",
    "wasn't", "weren't", "hasn't", "haven't", "false", "fake", "hoax", "myth",
    "refuted", "debunked", "disproved", "denied",
}


def detect_claim_polarity(text: str) -> str:
    """Return 'negative' if claim asserts negation/refutation, else 'affirmative'."""
    tokens = re.findall(r"\b[a-z']+\b", (text or "").lower())
    hits = sum(1 for tok in tokens if tok in NEGATION_WORDS)
    return "negative" if hits % 2 == 1 else "affirmative"
