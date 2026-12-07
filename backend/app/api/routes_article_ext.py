from __future__ import annotations

from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.deps import get_authorized_article, get_optional_user, serialize_claim
from app.database.session import get_db
from app.models.models import Claim, User
from app.schemas.schemas import ClaimOut, EvidenceMatchOut, EvidenceSourceOut, SourceCredibilityOut

router = APIRouter(tags=["Article Inspection & Triage"])


class ClaimPriorityPatch(BaseModel):
    importance: Literal["high", "medium", "low"]


@router.get("/articles/{article_id}/status")
def get_article_status(
    article_id: str,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    article = get_authorized_article(db, article_id, current_user, require_owner=False)
    verified_cnt = sum(1 for c in article.claims if c.verification_status == "verified")
    return {
        "article_id": article.id,
        "status": article.status,
        "claims_total": len(article.claims),
        "claims_verified": verified_cnt,
        "error_message": article.error_message,
    }


@router.get("/articles/{article_id}/credibility", response_model=SourceCredibilityOut)
def get_article_credibility(
    article_id: str,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    article = get_authorized_article(db, article_id, current_user, require_owner=False)
    cred = article.credibility
    if not cred:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Credibility assessment not available.")
    return SourceCredibilityOut(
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


@router.get("/articles/{article_id}/evidence")
def get_article_evidence(
    article_id: str,
    stance: Optional[str] = Query(default=None),
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    article = get_authorized_article(db, article_id, current_user, require_owner=False)
    items = []
    for claim in article.claims:
        for m in claim.evidence_matches:
            if stance and stance != "All" and m.stance != stance:
                continue
            items.append(
                {
                    "claim_id": claim.id,
                    "claim_code": claim.claim_code,
                    "match": EvidenceMatchOut(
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
                    ).model_dump(),
                }
            )
    return {"article_id": article.id, "total": len(items), "evidence": items}


@router.patch("/articles/{article_id}/claims/{claim_id}/priority", response_model=ClaimOut)
def patch_claim_priority(
    article_id: str,
    claim_id: str,
    payload: ClaimPriorityPatch,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    article = get_authorized_article(db, article_id, current_user, require_owner=False)
    if article.user_id and (not current_user or article.user_id != current_user.id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied.")
    claim = db.query(Claim).filter(Claim.id == claim_id, Claim.article_id == article.id).first()
    if not claim:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Claim not found.")
    claim.importance = payload.importance
    claim.importance_score = 0.85 if payload.importance == "high" else (0.65 if payload.importance == "medium" else 0.4)
    claim.is_user_edited = True
    db.commit()
    db.refresh(claim)
    return serialize_claim(claim)
