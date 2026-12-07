from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass
class ReadabilityMetrics:
    word_count: int
    unique_word_count: int
    lexical_diversity: float
    avg_word_length: float
    complexity_band: str


def compute_readability_metrics(text: str) -> ReadabilityMetrics:
    words = re.findall(r"\b[a-zA-Z]{2,}\b", (text or "").lower())
    if not words:
        return ReadabilityMetrics(0, 0, 0.0, 0.0, "empty")

    unique_cnt = len(set(words))
    div = round(unique_cnt / len(words), 3)
    avg_len = round(sum(len(w) for w in words) / len(words), 2)
    if avg_len >= 6.0:
        band = "technical"
    elif avg_len >= 4.8:
        band = "standard_editorial"
    else:
        band = "accessible"
    return ReadabilityMetrics(len(words), unique_cnt, div, avg_len, band)
