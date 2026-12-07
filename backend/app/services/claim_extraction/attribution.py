from __future__ import annotations

import re
from typing import List

ACCORDING_TO_RE = re.compile(
    r"\b[Aa]ccording to\s+(?:the\s+)?([A-Z][A-Za-z0-9.&'\-]+(?:\s+[A-Z][A-Za-z0-9.&'\-]+){0,4})",
)
SAID_RE = re.compile(
    r"\b([A-Z][A-Za-z0-9.&'\-]+(?:\s+[A-Z][A-Za-z0-9.&'\-]+){0,3})\s+(?:said|stated|reported|confirmed|announced|warned)\b",
)


def extract_attributed_speakers(text: str) -> List[str]:
    """Identify named institutional or individual speakers cited in a claim or paragraph."""
    speakers: List[str] = []
    seen = set()
    for pattern in (ACCORDING_TO_RE, SAID_RE):
        for m in pattern.finditer(text or ""):
            name = m.group(1).strip(" ,.;:")
            if len(name) >= 2 and name not in seen:
                seen.add(name)
                speakers.append(name)
    return speakers
