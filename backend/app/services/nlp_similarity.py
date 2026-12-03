from __future__ import annotations

import math
import re
from collections import Counter
from typing import Dict, List

STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with", "by",
    "from", "as", "is", "are", "was", "were", "be", "been", "being", "that", "this", "these",
    "those", "it", "its", "they", "their", "them", "he", "she", "his", "her", "we", "our",
}


def _tokenize(text: str) -> List[str]:
    words = [w for w in re.findall(r"\b[a-z0-9]{2,}\b", text.lower()) if w not in STOPWORDS]
    bigrams = [f"{words[i]}_{words[i + 1]}" for i in range(len(words) - 1)]
    return words + bigrams


def tfidf_cosine_similarities(query: str, docs: List[str]) -> List[float]:
    """Compute TF-IDF unigram+bigram cosine similarities between a query and a list of documents."""
    all_texts = [query] + docs
    tokenized = [_tokenize(t) for t in all_texts]
    n_docs = len(tokenized)
    if n_docs <= 1:
        return []

    df: Counter[str] = Counter()
    for tokens in tokenized:
        for tok in set(tokens):
            df[tok] += 1

    def vectorize(tokens: List[str]) -> Dict[str, float]:
        if not tokens:
            return {}
        tf = Counter(tokens)
        vec: Dict[str, float] = {}
        for tok, cnt in tf.items():
            idf = math.log((1 + n_docs) / (1 + df[tok])) + 1.0
            vec[tok] = (1.0 + math.log(cnt)) * idf
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        return {k: v / norm for k, v in vec.items()}

    q_vec = vectorize(tokenized[0])
    scores: List[float] = []
    for doc_tokens in tokenized[1:]:
        d_vec = vectorize(doc_tokens)
        if not q_vec or not d_vec:
            scores.append(0.0)
            continue
        dot = sum(q_vec[k] * d_vec[k] for k in q_vec.keys() & d_vec.keys())
        scores.append(round(dot, 4))
    return scores
