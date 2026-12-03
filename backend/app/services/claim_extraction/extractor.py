from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Dict, List, Tuple

from app.schemas.schemas import CLAIM_CATEGORIES
from app.services.nlp_similarity import tfidf_cosine_similarities

OPINION_MARKERS = (
    "i think",
    "i believe",
    "in my opinion",
    "in our view",
    "we believe",
    "arguably",
    "perhaps",
    "probably the best",
    "should be",
    "ought to",
    "must be",
    "it seems",
    "editorial:",
    "commentary:",
)

FACTUAL_VERBS = (
    "is",
    "are",
    "was",
    "were",
    "has",
    "have",
    "had",
    "increased",
    "decreased",
    "rose",
    "fell",
    "declined",
    "grew",
    "reported",
    "published",
    "announced",
    "passed",
    "signed",
    "confirmed",
    "reached",
    "exceeded",
    "recorded",
    "accounts for",
    "produces",
    "launched",
    "banned",
    "approved",
    "reduced",
    "emits",
    "causes",
    "prevents",
    "costs",
)

CATEGORY_KEYWORDS: Dict[str, Tuple[str, ...]] = {
    "Politics": ("election", "parliament", "congress", "senate", "president", "prime minister", "government", "policy", "bill", "law", "vote", "minister", "party"),
    "Economy": ("gdp", "inflation", "economy", "economic", "market", "stock", "unemployment", "tax", "budget", "trade", "tariff", "billion", "trillion", "bank", "interest rate", "wages"),
    "Health": ("vaccine", "virus", "disease", "hospital", "cancer", "who", "cdc", "fda", "medicine", "clinical", "patient", "mortality", "pandemic", "health", "drug", "mental health"),
    "Science": ("study", "research", "scientists", "experiment", "physics", "biology", "astronomy", "nasa", "dna", "species", "peer-reviewed", "journal", "quantum", "discovery"),
    "Technology": ("ai", "artificial intelligence", "software", "chip", "semiconductor", "cyber", "internet", "algorithm", "smartphone", "5g", "quantum computing", "data center", "social media"),
    "Environment": ("climate", "emissions", "carbon", "co2", "renewable", "solar", "wind", "temperature", "warming", "glacier", "deforestation", "pollution", "biodiversity", "ipcc", "fossil fuel"),
    "Sports": ("olympics", "world cup", "championship", "tournament", "athlete", "match", "league", "medal", "stadium", "coach", "score", "fifa"),
    "Education": ("university", "school", "students", "literacy", "graduation", "tuition", "curriculum", "teachers", "stem", "college", "scholarship"),
    "Crime": ("police", "arrest", "court", "verdict", "murder", "fraud", "cybercrime", "prison", "indictment", "fbi", "crime rate", "convicted"),
    "International Affairs": ("un", "united nations", "nato", "treaty", "sanctions", "diplomatic", "border", "foreign", "embassy", "summit", "geopolitical", "refugee", "ceasefire"),
    "Social Issues": ("poverty", "housing", "inequality", "homelessness", "immigration", "civil rights", "gender", "diversity", "community", "welfare", "minimum wage"),
}

KNOWN_LOCATIONS = {
    "India", "United States", "U.S.", "USA", "China", "Europe", "European Union", "UK", "United Kingdom",
    "London", "Washington", "New Delhi", "Beijing", "Tokyo", "Paris", "Berlin", "Geneva", "Africa",
    "Asia", "Global", "World", "California", "Texas", "New York", "Antarctica", "Arctic",
}

KNOWN_ORGS = {
    "WHO", "UN", "NASA", "IPCC", "IMF", "World Bank", "CDC", "FDA", "OECD", "UNESCO", "WTO", "EU",
    "NOAA", "IEA", "Reuters", "Associated Press", "AP", "BBC", "United Nations", "European Commission",
}

DATE_PATTERN = re.compile(
    r"\b(?:(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\s+\d{1,2}(?:,\s*\d{4})?|\d{4}-\d{2}-\d{2}|(?:19|20)\d{2})\b"
)
NUMBER_PATTERN = re.compile(
    r"(?:\$|€|£|₹)?\b\d[\d,]*(?:\.\d+)?\s*(?:%|percent|billion|million|trillion|thousand|km|miles|GW|MW|kg|tons|tonnes|degrees|°C|°F)?\b",
    re.IGNORECASE,
)


@dataclass
class ExtractedClaimItem:
    original_text: str
    simplified_claim: str
    category: str
    importance: str
    importance_score: float
    is_factual: bool
    has_statistics: bool
    numerical_values: List[str] = field(default_factory=list)
    dates_mentioned: List[str] = field(default_factory=list)
    entities: List[Tuple[str, str]] = field(default_factory=list)  # (text, type)
    position_index: int = 0


def classify_category(text: str) -> str:
    lower = text.lower()
    best_cat = "Politics"
    best_score = 0
    for cat in CLAIM_CATEGORIES:
        keywords = CATEGORY_KEYWORDS.get(cat, ())
        score = sum(1 for kw in keywords if re.search(rf"\b{re.escape(kw)}\b", lower))
        if score > best_score:
            best_score = score
            best_cat = cat
    return best_cat


def extract_entities(text: str) -> Tuple[List[Tuple[str, str]], List[str], List[str]]:
    entities: List[Tuple[str, str]] = []
    seen = set()

    dates = list(dict.fromkeys(DATE_PATTERN.findall(text)))
    for d in dates:
        if (d, "DATE") not in seen:
            entities.append((d, "DATE"))
            seen.add((d, "DATE"))

    raw_nums = [n.strip() for n in NUMBER_PATTERN.findall(text) if re.search(r"\d", n)]
    # Exclude standalone 4-digit years already captured as dates
    date_set = set(dates)
    numbers = [n for n in dict.fromkeys(raw_nums) if n not in date_set and len(n) <= 32]
    for n in numbers:
        if (n, "NUMBER") not in seen:
            entities.append((n, "NUMBER"))
            seen.add((n, "NUMBER"))

    for loc in KNOWN_LOCATIONS:
        if re.search(rf"\b{re.escape(loc)}\b", text):
            if (loc, "LOCATION") not in seen:
                entities.append((loc, "LOCATION"))
                seen.add((loc, "LOCATION"))

    for org in KNOWN_ORGS:
        if re.search(rf"\b{re.escape(org)}\b", text):
            if (org, "ORG") not in seen:
                entities.append((org, "ORG"))
                seen.add((org, "ORG"))

    # Capitalized multi-word phrases (likely PERSON or ORG)
    for match in re.findall(r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,2})\b", text):
        if match in KNOWN_LOCATIONS or match in KNOWN_ORGS:
            continue
        if match.split()[0] in {"The", "This", "That", "In", "On", "According", "However", "Meanwhile", "Since"}:
            continue
        etype = "ORG" if any(w in match for w in ("Institute", "University", "Ministry", "Bank", "Council", "Agency", "Corp", "Inc")) else "PERSON"
        if (match, etype) not in seen:
            entities.append((match, etype))
            seen.add((match, etype))

    return entities[:12], numbers[:8], dates[:8]


def is_checkworthy_sentence(sentence: str) -> Tuple[bool, float]:
    s = sentence.strip()
    if len(s) < 28 or len(s) > 480:
        return False, 0.0
    if s.endswith("?"):
        return False, 0.0

    lower = s.lower()
    if any(marker in lower for marker in OPINION_MARKERS):
        return False, 0.1

    score = 0.25
    has_num = bool(re.search(r"\d", s))
    if has_num:
        score += 0.25
    if any(re.search(rf"\b{re.escape(v)}\b", lower) for v in FACTUAL_VERBS):
        score += 0.2
    if re.search(r"\b(?:[A-Z][a-z]{2,}|WHO|UN|NASA|GDP|IPCC|EU|USA|UK)\b", s):
        score += 0.15
    if any(w in lower for w in ("%", "percent", "million", "billion", "study", "report", "data", "official", "according to")):
        score += 0.15

    return score >= 0.5, min(round(score, 2), 1.0)


def simplify_claim_text(sentence: str) -> str:
    cleaned = re.sub(r"^\s*(?:However|Meanwhile|Additionally|Furthermore|Moreover|In addition),\s+", "", sentence.strip())
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned


def deduplicate_claims(candidates: List[ExtractedClaimItem], threshold: float = 0.72) -> List[ExtractedClaimItem]:
    if len(candidates) <= 1:
        return candidates
    kept: List[ExtractedClaimItem] = []
    for item in candidates:
        if not kept:
            kept.append(item)
            continue
        item_words = set(re.findall(r"\b[a-z0-9]{2,}\b", item.simplified_claim.lower()))
        sims = tfidf_cosine_similarities(item.simplified_claim, [k.simplified_claim for k in kept])
        is_dup = False
        for k_idx, k_item in enumerate(kept):
            k_words = set(re.findall(r"\b[a-z0-9]{2,}\b", k_item.simplified_claim.lower()))
            jaccard = len(item_words & k_words) / max(len(item_words | k_words), 1)
            if sims[k_idx] >= threshold or jaccard >= 0.72:
                is_dup = True
                break
        if not is_dup:
            kept.append(item)
    return kept


def extract_claims_from_text(text: str, max_claims: int = 12) -> List[ExtractedClaimItem]:
    normalized = re.sub(r"\s+", " ", text).strip()
    raw_sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'])", normalized)

    candidates: List[ExtractedClaimItem] = []
    for idx, sent in enumerate(raw_sentences):
        ok, base_score = is_checkworthy_sentence(sent)
        if not ok:
            continue

        entities, numbers, dates = extract_entities(sent)
        has_stats = bool(numbers) or "%" in sent or "percent" in sent.lower()
        # Early sentences often carry higher importance
        pos_bonus = 0.1 if idx < 4 else 0.0
        imp_score = min(round(base_score + pos_bonus + (0.1 if has_stats else 0.0), 2), 1.0)
        if imp_score >= 0.78:
            importance = "high"
        elif imp_score >= 0.58:
            importance = "medium"
        else:
            importance = "low"

        candidates.append(
            ExtractedClaimItem(
                original_text=sent.strip(),
                simplified_claim=simplify_claim_text(sent),
                category=classify_category(sent),
                importance=importance,
                importance_score=imp_score,
                is_factual=True,
                has_statistics=has_stats,
                numerical_values=numbers,
                dates_mentioned=dates,
                entities=entities,
                position_index=len(candidates),
            )
        )

    deduped = deduplicate_claims(candidates)
    # Fallback: if no sentence passed strict checkworthy filter, extract top declarative sentences
    if not deduped and raw_sentences:
        for idx, sent in enumerate(raw_sentences[:3]):
            if len(sent.strip()) >= 25 and not sent.strip().endswith("?"):
                entities, numbers, dates = extract_entities(sent)
                deduped.append(
                    ExtractedClaimItem(
                        original_text=sent.strip(),
                        simplified_claim=simplify_claim_text(sent),
                        category=classify_category(sent),
                        importance="medium",
                        importance_score=0.55,
                        is_factual=True,
                        has_statistics=bool(numbers),
                        numerical_values=numbers,
                        dates_mentioned=dates,
                        entities=entities,
                        position_index=idx,
                    )
                )

    for pos, item in enumerate(deduped[:max_claims]):
        item.position_index = pos
    return deduped[:max_claims]
