from __future__ import annotations

from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.core.token_blacklist import token_blacklist
from app.database.session import get_db
from app.models.models import Article, Claim, User
from app.schemas.schemas import (
    ArticleDetailOut,
    ArticleSummaryOut,
    ClaimEntityOut,
    ClaimOut,
    EvidenceMatchOut,
    EvidenceSourceOut,
    ProfileOut,
    SettingsOut,
    SourceCredibilityOut,
    UserOut,
    VerificationResultOut,
)
from app.services.pipeline import compute_article_overall_verdict

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    if not credentials or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
        )
    payload = decode_access_token(credentials.credentials)
    if token_blacklist.is_revoked(str(payload.get("jti", ""))):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Session token has been revoked. Please sign in again.")
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token subject.")
    user = db.query(User).filter(User.id == user_id, User.is_active.is_(True)).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User account not found or inactive.")
    return user


def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> Optional[User]:
    if not credentials or not credentials.credentials:
        return None
    try:
        payload = decode_access_token(credentials.credentials)
        user_id = payload.get("sub")
        if not user_id:
            return None
        return db.query(User).filter(User.id == user_id, User.is_active.is_(True)).first()
    except HTTPException:
        return None


def serialize_user(user: User) -> UserOut:
    prof = user.profile
    sett = user.settings
    return UserOut(
        id=user.id,
        email=user.email,
        username=user.username,
        role=user.role,
        is_active=user.is_active,
        created_at=user.created_at,
        last_login_at=user.last_login_at,
        profile=ProfileOut(
            full_name=prof.full_name if prof else "",
            organization=prof.organization if prof else "",
            bio=prof.bio if prof else "",
            avatar_url=prof.avatar_url if prof else "",
        ),
        settings=SettingsOut(
            theme=sett.theme if sett else "light",
            email_notifications=sett.email_notifications if sett else True,
            weekly_digest=sett.weekly_digest if sett else False,
            save_history_default=sett.save_history_default if sett else True,
            share_anonymized_metrics=sett.share_anonymized_metrics if sett else False,
            preferred_language=sett.preferred_language if sett else "en",
        ),
    )


def serialize_claim(claim: Claim) -> ClaimOut:
    vr = claim.verification_result
    return ClaimOut(
        id=claim.id,
        article_id=claim.article_id,
        claim_code=claim.claim_code,
        original_text=claim.original_text,
        simplified_claim=claim.simplified_claim,
        category=claim.category,
        importance=claim.importance,
        importance_score=claim.importance_score,
        is_factual=claim.is_factual,
        has_statistics=claim.has_statistics,
        numerical_values=claim.numerical_values or [],
        dates_mentioned=claim.dates_mentioned or [],
        verification_status=claim.verification_status,
        is_user_edited=claim.is_user_edited,
        position_index=claim.position_index,
        entities=[
            ClaimEntityOut(id=e.id, entity_text=e.entity_text, entity_type=e.entity_type)
            for e in claim.entities
        ],
        evidence_matches=[
            EvidenceMatchOut(
                id=m.id,
                stance=m.stance,
                excerpt=m.excerpt,
                rationale=m.rationale,
                relevance_score=m.relevance_score,
                source=EvidenceSourceOut(
                    id=m.source.id,
                    title=m.source.title,
                    publisher=m.source.publisher,
                    url=m.source.url,
                    domain=m.source.domain,
                    published_at=m.source.published_at,
                    source_tier=m.source.source_tier,
                    credibility_score=m.source.credibility_score,
                    is_independent=m.source.is_independent,
                    independence_note=m.source.independence_note,
                    provider=m.source.provider,
                ),
            )
            for m in claim.evidence_matches
        ],
        verification_result=(
            VerificationResultOut(
                id=vr.id,
                verdict=vr.verdict,
                confidence_level=vr.confidence_level,
                confidence_score=vr.confidence_score,
                explanation=vr.explanation,
                missing_context=vr.missing_context,
                limitations=vr.limitations,
                supporting_count=vr.supporting_count,
                contradicting_count=vr.contradicting_count,
                is_demo_mode=vr.is_demo_mode,
                updated_at=vr.updated_at,
            )
            if vr
            else None
        ),
    )


def serialize_article_summary(article: Article) -> ArticleSummaryOut:
    return ArticleSummaryOut(
        id=article.id,
        input_type=article.input_type,
        source_url=article.source_url,
        domain=article.domain,
        title=article.title,
        author=article.author,
        published_at=article.published_at,
        language=article.language,
        primary_category=article.primary_category,
        status=article.status,
        summary=article.summary,
        word_count=article.word_count,
        is_public_sample=article.is_public_sample,
        is_demo_data=article.is_demo_data,
        claims_count=len(article.claims),
        created_at=article.created_at,
        updated_at=article.updated_at,
        credibility_score=article.credibility.overall_score if article.credibility else None,
        overall_verdict=compute_article_overall_verdict(article),
    )


def serialize_article_detail(article: Article) -> ArticleDetailOut:
    summary = serialize_article_summary(article)
    cred = article.credibility
    content = article.content
    return ArticleDetailOut(
        **summary.model_dump(),
        error_message=article.error_message,
        raw_text=content.raw_text if content else "",
        cleaned_text=content.cleaned_text if content else "",
        extraction_method=content.extraction_method if content else "",
        claims=[serialize_claim(c) for c in article.claims],
        credibility=(
            SourceCredibilityOut(
                overall_score=cred.overall_score,
                rating_label=cred.rating_label,
                publisher_transparency=cred.publisher_transparency,
                author_availability=cred.author_availability,
                citation_density=cred.citation_density,
                sensationalism_score=cred.sensationalism_score,
                headline_consistency=cred.headline_consistency,
                publication_date_present=cred.publication_date_present,
                documentation_present=cred.documentation_present,
                indicators=cred.indicators or [],
                assessment_summary=cred.assessment_summary,
            )
            if cred
            else None
        ),
    )


def get_authorized_article(db: Session, article_id: str, user: Optional[User], require_owner: bool = False) -> Article:
    article = db.query(Article).filter(Article.id == article_id).first()
    if not article:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Article analysis not found.")

    if require_owner:
        if not user or article.user_id != user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have permission to modify this record.")
        return article

    # Read access: owner, or public sample, or guest-created anonymous record (user_id is None)
    if article.is_public_sample or article.user_id is None:
        return article
    if user and article.user_id == user.id:
        return article
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access restricted to the record owner.")
