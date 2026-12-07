from __future__ import annotations

import re


def compute_text_metrics(cleaned_text: str, words_per_minute: int = 220) -> dict:
    """Compute word count, sentence count, average sentence length, and reading time estimate."""
    if not cleaned_text or not cleaned_text.strip():
        return {"word_count": 0, "sentence_count": 0, "avg_sentence_words": 0.0, "reading_time_minutes": 0}
    words = re.findall(r"\b\w+\b", cleaned_text)
    sentences = [s.strip() for s in re.split(r"[.!?]+", cleaned_text) if len(s.strip()) >= 3]
    word_count = len(words)
    sentence_count = max(len(sentences), 1)
    reading_minutes = max(1, (word_count + words_per_minute - 1) // words_per_minute) if word_count > 0 else 0
    return {
        "word_count": word_count,
        "sentence_count": sentence_count,
        "avg_sentence_words": round(word_count / sentence_count, 1),
        "reading_time_minutes": reading_minutes,
    }
