from __future__ import annotations

from collections import Counter
from typing import Optional

from sqlalchemy.orm import Session

from app.models.models import (
    AnalysisHistory,
    Article,
    ArticleContent,
    AuditLog,
    Claim,
    ClaimAnalysis,
    ClaimEntity,
    EvidenceMatch,
    EvidenceSource,
    SourceCredibility,
    User,
    VerificationResult,
)
from app.services.article_extraction.extractor import ExtractedArticle
from app.services.claim_extraction.extractor import extract_claims_from_text, extract_entities, simplify_claim_text
from app.services.credibility_analysis.analyzer import analyze_article_credibility
from app.services.fact_verification.verifier import verify_claim_against_evidence


def verify_and_persist_claim(db: Session, claim: Claim, article_domain: Optional[str] = None) -> VerificationResult:
    # Clear prior verification state on re-verification
    db.query(EvidenceMatch).filter(EvidenceMatch.claim_id == claim.id).delete()
    db.query(ClaimAnalysis).filter(ClaimAnalysis.claim_id == claim.id).delete()
    db.query(VerificationResult).filter(VerificationResult.claim_id == claim.id).delete()
    db.flush()

    outcome = verify_claim_against_evidence(claim.simplified_claim, article_domain=article_domain)

    top_rel = max((e.relevance_score for e in outcome.evidence), default=0.0)
    analysis = ClaimAnalysis(
        claim_id=claim.id,
        factual_assertion=claim.simplified_claim,
        search_queries=[claim.simplified_claim[:120]],
        similarity_top_score=round(top_rel, 3),
        provider_used=outcome.provider_used,
        notes=f"Evaluated {len(outcome.evidence)} source(s) via {outcome.provider_used}.",
    )
    db.add(analysis)

    for ev in outcome.evidence:
        source = db.query(EvidenceSource).filter(EvidenceSource.url == ev.url).first()
        if not source:
            source = EvidenceSource(
                title=ev.title,
                publisher=ev.publisher,
                url=ev.url,
                domain=ev.domain,
                published_at=ev.published_at,
                source_tier=ev.source_tier,
                credibility_score=ev.credibility_score,
                is_independent=ev.is_independent,
                independence_note=ev.independence_note,
                provider=ev.provider,
            )
            db.add(source)
            db.flush()

        match = EvidenceMatch(
            claim_id=claim.id,
            source_id=source.id,
            stance=ev.stance_hint,
            excerpt=ev.excerpt,
            rationale=ev.rationale,
            relevance_score=ev.relevance_score,
        )
        db.add(match)

    vr = VerificationResult(
        claim_id=claim.id,
        verdict=outcome.verdict,
        confidence_level=outcome.confidence_level,
        confidence_score=outcome.confidence_score,
        explanation=outcome.explanation,
        missing_context=outcome.missing_context,
        limitations=outcome.limitations,
        supporting_count=outcome.supporting_count,
        contradicting_count=outcome.contradicting_count,
        is_demo_mode=outcome.is_demo_mode,
    )
    db.add(vr)
    claim.verification_status = "verified"
    db.flush()
    return vr


def compute_article_overall_verdict(article: Article) -> str:
    verdicts = [c.verification_result.verdict for c in article.claims if c.verification_result]
    if not verdicts:
        return "UNVERIFIED"
    if any(v in ("FALSE", "MOSTLY FALSE") for v in verdicts) and any(v in ("TRUE", "MOSTLY TRUE") for v in verdicts):
        return "PARTIALLY TRUE"
    if any(v == "FALSE" for v in verdicts):
        return "FALSE"
    if any(v == "MISLEADING" for v in verdicts):
        return "MISLEADING"
    if any(v == "MOSTLY FALSE" for v in verdicts):
        return "MOSTLY FALSE"
    if all(v == "TRUE" for v in verdicts):
        return "TRUE"
    if all(v in ("TRUE", "MOSTLY TRUE") for v in verdicts):
        return "MOSTLY TRUE"
    if all(v in ("UNVERIFIED", "INSUFFICIENT EVIDENCE") for v in verdicts):
        return "INSUFFICIENT EVIDENCE" if "INSUFFICIENT EVIDENCE" in verdicts else "UNVERIFIED"
    return Counter(verdicts).most_common(1)[0][0]


def sync_history_snapshot(db: Session, article: Article) -> None:
    if not article.user_id:
        return
    claims = db.query(Claim).filter(Claim.article_id == article.id).all()
    true_cnt = 0
    false_mis_cnt = 0
    unver_cnt = 0
    for c in claims:
        v = c.verification_result.verdict if c.verification_result else "UNVERIFIED"
        if v in ("TRUE", "MOSTLY TRUE"):
            true_cnt += 1
        elif v in ("FALSE", "MOSTLY FALSE", "MISLEADING"):
            false_mis_cnt += 1
        else:
            unver_cnt += 1

    overall_verdict = compute_article_overall_verdict(article)
    cred_score = article.credibility.overall_score if article.credibility else 0.0

    hist = (
        db.query(AnalysisHistory)
        .filter(AnalysisHistory.article_id == article.id, AnalysisHistory.user_id == article.user_id)
        .first()
    )
    if not hist:
        hist = AnalysisHistory(
            user_id=article.user_id,
            article_id=article.id,
            title_snapshot=article.title,
            category_snapshot=article.primary_category,
            overall_verdict=overall_verdict,
            claims_count=len(claims),
            verified_true_count=true_cnt,
            false_or_misleading_count=false_mis_cnt,
            unverified_count=unver_cnt,
            credibility_score=cred_score,
        )
        db.add(hist)
    else:
        hist.title_snapshot = article.title
        hist.category_snapshot = article.primary_category
        hist.overall_verdict = overall_verdict
        hist.claims_count = len(claims)
        hist.verified_true_count = true_cnt
        hist.false_or_misleading_count = false_mis_cnt
        hist.unverified_count = unver_cnt
        hist.credibility_score = cred_score
    db.flush()


def persist_extracted_article(
    db: Session,
    extracted: ExtractedArticle,
    input_type: str,
    user: Optional[User] = None,
    auto_verify: bool = True,
    is_public_sample: bool = False,
    is_demo_data: bool = False,
) -> Article:
    claims_extracted = extract_claims_from_text(extracted.cleaned_text)
    cat_counts = Counter(c.category for c in claims_extracted)
    primary_category = cat_counts.most_common(1)[0][0] if cat_counts else "Politics"

    article = Article(
        user_id=user.id if user else None,
        input_type=input_type,
        source_url=extracted.source_url,
        domain=extracted.domain,
        title=extracted.title,
        author=extracted.author,
        published_at=extracted.published_at,
        language=extracted.language,
        primary_category=primary_category,
        status="extracted",
        summary=extracted.summary,
        word_count=extracted.word_count,
        is_public_sample=is_public_sample,
        is_demo_data=is_demo_data,
    )
    db.add(article)
    db.flush()

    content = ArticleContent(
        article_id=article.id,
        raw_text=extracted.raw_text,
        cleaned_text=extracted.cleaned_text,
        file_name=extracted.file_name,
        extraction_method=extracted.extraction_method,
    )
    db.add(content)

    cred_res = analyze_article_credibility(
        title=extracted.title,
        cleaned_text=extracted.cleaned_text,
        author=extracted.author,
        domain=extracted.domain,
        published_at=extracted.published_at,
    )
    cred = SourceCredibility(
        article_id=article.id,
        overall_score=cred_res.overall_score,
        rating_label=cred_res.rating_label,
        publisher_transparency=cred_res.publisher_transparency,
        author_availability=cred_res.author_availability,
        citation_density=cred_res.citation_density,
        sensationalism_score=cred_res.sensationalism_score,
        headline_consistency=cred_res.headline_consistency,
        publication_date_present=cred_res.publication_date_present,
        documentation_present=cred_res.documentation_present,
        indicators=cred_res.indicators,
        assessment_summary=cred_res.assessment_summary,
    )
    db.add(cred)

    created_claims = []
    for idx, c_item in enumerate(claims_extracted, start=1):
        claim = Claim(
            article_id=article.id,
            claim_code=f"CLM-{idx:02d}",
            original_text=c_item.original_text,
            simplified_claim=c_item.simplified_claim,
            category=c_item.category,
            importance=c_item.importance,
            importance_score=c_item.importance_score,
            is_factual=c_item.is_factual,
            has_statistics=c_item.has_statistics,
            numerical_values=c_item.numerical_values,
            dates_mentioned=c_item.dates_mentioned,
            verification_status="pending",
            position_index=idx - 1,
        )
        db.add(claim)
        db.flush()

        for ent_text, ent_type in c_item.entities:
            db.add(ClaimEntity(claim_id=claim.id, entity_text=ent_text, entity_type=ent_type))
        created_claims.append(claim)

    if auto_verify:
        for claim in created_claims:
            verify_and_persist_claim(db, claim, article_domain=article.domain)
        article.status = "verified"

    db.flush()
    if user and (not user.settings or user.settings.save_history_default):
        sync_history_snapshot(db, article)

    if user:
        db.add(
            AuditLog(
                user_id=user.id,
                action="article_analyzed",
                resource_type="article",
                resource_id=article.id,
                details={"input_type": input_type, "claims_count": len(created_claims), "auto_verify": auto_verify},
            )
        )
    db.commit()
    db.refresh(article)
    return article


def add_manual_claim(
    db: Session,
    article: Article,
    original_text: str,
    simplified_claim: Optional[str],
    category: str,
    importance: str,
) -> Claim:
    existing_count = db.query(Claim).filter(Claim.article_id == article.id).count()
    entities, numbers, dates = extract_entities(original_text)
    imp_score = 0.85 if importance == "high" else (0.65 if importance == "medium" else 0.4)

    claim = Claim(
        article_id=article.id,
        claim_code=f"CLM-{existing_count + 1:02d}",
        original_text=original_text.strip(),
        simplified_claim=(simplified_claim or simplify_claim_text(original_text)).strip(),
        category=category,
        importance=importance,
        importance_score=imp_score,
        is_factual=True,
        has_statistics=bool(numbers),
        numerical_values=numbers,
        dates_mentioned=dates,
        verification_status="pending",
        is_user_edited=True,
        position_index=existing_count,
    )
    db.add(claim)
    db.flush()
    for ent_text, ent_type in entities:
        db.add(ClaimEntity(claim_id=claim.id, entity_text=ent_text, entity_type=ent_type))

    sync_history_snapshot(db, article)
    db.commit()
    db.refresh(claim)
    return claim
