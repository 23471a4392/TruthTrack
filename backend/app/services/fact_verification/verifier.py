from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

from app.core.config import get_settings
from app.integrations.providers import EvidenceCandidate, EvidenceRetriever, LLMExplanationAdapter


@dataclass
class VerificationOutcome:
    verdict: str
    confidence_level: str
    confidence_score: float
    explanation: str
    missing_context: str
    limitations: str
    supporting_count: int
    contradicting_count: int
    evidence: List[EvidenceCandidate]
    provider_used: str
    is_demo_mode: bool


def verify_claim_against_evidence(
    claim_text: str,
    article_domain: Optional[str] = None,
) -> VerificationOutcome:
    settings = get_settings()
    retriever = EvidenceRetriever()
    evidence, provider_used = retriever.retrieve(claim_text, domain_to_avoid=article_domain)
    status = settings.provider_status()
    is_demo = status["demo_mode"]

    supporting = [e for e in evidence if e.stance_hint == "supporting" and e.is_independent]
    contradicting = [e for e in evidence if e.stance_hint == "contradicting" and e.is_independent]
    neutral = [e for e in evidence if e.stance_hint == "neutral"]

    # Check if we have explicit factcheck verdict hints from Google Fact Check API
    fc_hints = [e.verdict_hint for e in evidence if e.verdict_hint]

    missing_parts = [e.missing_context_hint for e in evidence if e.missing_context_hint]
    missing_context = " ".join(dict.fromkeys(missing_parts)).strip()

    if not evidence:
        return VerificationOutcome(
            verdict="INSUFFICIENT EVIDENCE",
            confidence_level="low",
            confidence_score=0.2,
            explanation=(
                "Insufficient evidence available in the verified local primary-source corpus to confirm or refute this claim. "
                + (
                    "External live fact-check and web search APIs are not configured in Demo/Local Mode."
                    if is_demo
                    else "External search providers returned no authoritative primary-source matches."
                )
            ),
            missing_context="No corroborating or refuting primary documentation could be retrieved for the specific assertion.",
            limitations=(
                "Demo/Local Mode only checks the curated primary-source reference corpus unless GOOGLE_FACTCHECK_API_KEY and SEARCH_API_KEY are configured. "
                "TruthTrack never guesses a verdict without source evidence."
            ),
            supporting_count=0,
            contradicting_count=0,
            evidence=[],
            provider_used=provider_used,
            is_demo_mode=is_demo,
        )

    sup_weight = sum(e.credibility_score * e.relevance_score * (1.2 if e.source_tier == "primary" else 1.0) for e in supporting)
    con_weight = sum(e.credibility_score * e.relevance_score * (1.2 if e.source_tier == "primary" else 1.0) for e in contradicting)

    if supporting and not contradicting:
        if sup_weight >= 0.9 and not missing_context:
            verdict = "TRUE"
            conf_score = min(0.92, 0.72 + len(supporting) * 0.08)
        elif missing_context:
            verdict = "MOSTLY TRUE"
            conf_score = min(0.86, 0.68 + len(supporting) * 0.07)
        else:
            verdict = "MOSTLY TRUE"
            conf_score = 0.72
        explanation = (
            f"Supported by {len(supporting)} independent authoritative source(s) "
            f"({', '.join(e.publisher for e in supporting[:2])}). "
            + supporting[0].rationale
        )
    elif contradicting and not supporting:
        if con_weight >= 0.85:
            verdict = "FALSE"
            conf_score = min(0.93, 0.74 + len(contradicting) * 0.08)
        else:
            verdict = "MOSTLY FALSE"
            conf_score = 0.72
        explanation = (
            f"Contradicted by {len(contradicting)} independent authoritative source(s) "
            f"({', '.join(e.publisher for e in contradicting[:2])}). "
            + contradicting[0].rationale
        )
    elif supporting and contradicting:
        if missing_context or abs(sup_weight - con_weight) < 0.35:
            verdict = "MISLEADING" if missing_context else "PARTIALLY TRUE"
        elif sup_weight > con_weight:
            verdict = "PARTIALLY TRUE"
        else:
            verdict = "MOSTLY FALSE"
        conf_score = 0.64
        explanation = (
            f"Mixed evidence found: {len(supporting)} supporting source(s) vs {len(contradicting)} contradicting source(s). "
            "Review both columns in the Evidence Explorer before drawing conclusions."
        )
    else:
        # Only neutral topical matches
        verdict = "UNVERIFIED"
        conf_score = 0.38
        explanation = (
            f"Retrieved {len(neutral)} topically related source(s) ({neutral[0].publisher}), "
            "but none directly confirm or refute the exact factual assertion in the claim."
        )
        if fc_hints:
            explanation += f" External fact-check rating noted: {fc_hints[0]}."

    if conf_score >= 0.78:
        conf_level = "high"
    elif conf_score >= 0.55:
        conf_level = "medium"
    else:
        conf_level = "low"

    limitations = (
        "Confidence reflects source agreement and primary-source coverage, not absolute epistemic certainty. "
        + (
            "Operating in Demo/Local Mode using curated institutional records; configure external API keys for live web-scale verification."
            if is_demo
            else "Automated source matching should be reviewed against full primary documents for time-sensitive updates."
        )
    )

    return VerificationOutcome(
        verdict=verdict,
        confidence_level=conf_level,
        confidence_score=round(conf_score, 2),
        explanation=explanation,
        missing_context=missing_context,
        limitations=limitations,
        supporting_count=len(supporting),
        contradicting_count=len(contradicting),
        evidence=evidence,
        provider_used=provider_used,
        is_demo_mode=is_demo,
    )


def answer_claim_followup(
    claim_text: str,
    verdict: str,
    explanation: str,
    missing_context: str,
    limitations: str,
    evidence_items: list,
    question: str,
) -> tuple[str, bool]:
    llm = LLMExplanationAdapter()
    evidence_dicts = [
        {
            "stance": m.stance,
            "publisher": m.source.publisher,
            "published_at": m.source.published_at or "undated",
            "excerpt": m.excerpt,
            "url": m.source.url,
        }
        for m in evidence_items
    ]
    llm_reply = llm.answer_followup(claim_text, verdict, evidence_dicts, question)
    if llm_reply:
        return llm_reply, False

    # Deterministic grounded follow-up answer built strictly from stored verification data
    q_low = question.lower()
    if not evidence_dicts:
        return (
            f"This claim is currently rated '{verdict}' because no authoritative supporting or contradicting sources were matched. "
            f"To investigate further: {limitations}",
            True,
        )

    if any(w in q_low for w in ("why", "reason", "explain", "how")):
        ans = f"Current verdict: {verdict}. {explanation}"
        if missing_context:
            ans += f" Important context: {missing_context}"
        return ans, True

    if any(w in q_low for w in ("source", "evidence", "link", "url", "who", "publish")):
        refs = "; ".join(f"{e['publisher']} ({e['published_at']}) [{e['stance']}]" for e in evidence_dicts[:4])
        return f"Retrieved sources for this claim: {refs}. Full excerpts and clickable links are listed in the Evidence Explorer.", True

    if any(w in q_low for w in ("context", "limitation", "caveat", "date", "when")):
        return (
            f"Context notes: {missing_context or 'No specific missing context flagged.'} "
            f"Verification limitations: {limitations}",
            True,
        )

    top = evidence_dicts[0]
    return (
        f"Based on the verified record ({verdict}), {top['publisher']} ({top['published_at']}) states: \"{top['excerpt']}\" "
        f"Assessment: {explanation}",
        True,
    )
