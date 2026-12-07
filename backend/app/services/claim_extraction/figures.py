from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List

MULTIPLIERS = {
    "thousand": 1_000.0,
    "million": 1_000_000.0,
    "billion": 1_000_000_000.0,
    "trillion": 1_000_000_000_000.0,
}

FIGURE_RE = re.compile(
    r"(?P<currency>[$€£₹])?\s*(?P<num>\d[\d,]*(?:\.\d+)?)\s*(?P<unit>%|percent|thousand|million|billion|trillion)?",
    re.IGNORECASE,
)


@dataclass
class NormalizedFigure:
    raw: str
    value: float
    kind: str  # currency | percentage | quantity
    currency: str = ""


def extract_normalized_figures(text: str) -> List[NormalizedFigure]:
    """Extract and normalize currencies, percentages, and scaled quantities from claim text."""
    results: List[NormalizedFigure] = []
    for m in FIGURE_RE.finditer(text or ""):
        raw = m.group(0).strip()
        num_str = m.group("num").replace(",", "")
        try:
            base_val = float(num_str)
        except ValueError:
            continue

        currency = m.group("currency") or ""
        unit = (m.group("unit") or "").lower()

        if unit in {"%", "percent"}:
            results.append(NormalizedFigure(raw=raw, value=base_val, kind="percentage"))
            continue

        mult = MULTIPLIERS.get(unit, 1.0)
        kind = "currency" if currency else "quantity"
        results.append(NormalizedFigure(raw=raw, value=base_val * mult, kind=kind, currency=currency))
    return results
