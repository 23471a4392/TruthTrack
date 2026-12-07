from __future__ import annotations

import re

EXTENDED_STOPWORDS = {
    "en": {"the", "and", "that", "with", "for", "from", "was", "were", "have"},
    "es": {"el", "la", "los", "las", "que", "con", "para", "por", "una"},
    "fr": {"le", "la", "les", "des", "que", "dans", "pour", "avec", "est"},
    "de": {"der", "die", "das", "und", "mit", "für", "von", "auf", "ist"},
    "pt": {"os", "as", "que", "com", "para", "por", "uma", "não", "mais"},
    "it": {"il", "la", "che", "con", "per", "una", "sono", "della", "anche"},
    "nl": {"de", "het", "een", "van", "en", "in", "dat", "op", "voor"},
}


def detect_extended_language(text: str) -> str:
    """Detect language across 8 supported scripts/stopword profiles."""
    if not text:
        return "en"
    if re.search(r"[\u0900-\u097F]", text):
        return "hi"
    tokens = set(re.findall(r"\b[a-zA-ZÀ-ÿ]{2,}\b", text.lower())[:350])
    best_lang, best_hits = "en", 0
    for lang, words in EXTENDED_STOPWORDS.items():
        hits = len(tokens & words)
        if hits > best_hits:
            best_hits = hits
            best_lang = lang
    return best_lang if best_hits >= 2 else "en"
