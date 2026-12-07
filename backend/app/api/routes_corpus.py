from __future__ import annotations

from collections import Counter
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.api.deps import serialize_claim
from app.database.session import get_db
from app.models.models import Article, Claim, EvidenceSource
from app.schemas.schemas import CLAIM_CATEGORIES, EvidenceSourceOut

router = APIRouter(tags=["Public Corpus & Sources"])


@router.get("/sources")
def list_evidence_sources(
    tier: Optional[str] = None,
    q: Optional[str] = None,
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    query = db.query(EvidenceSource)
    if tier and tier != "All":
        query = query.filter(EvidenceSource.source_tier == tier)
    if q and q.strip():
        term = f"%{q.strip()}%"
        query = query.filter((EvidenceSource.publisher.ilike(term)) | (EvidenceSource.title.ilike(term)))

    items = query.order_by(desc(EvidenceSource.credibility_score)).limit(limit).all()
    return {
        "total": len(items),
        "sources": [
            EvidenceSourceOut(
                id=s.id,
                title=s.title,
                publisher=s.publisher,
                url=s.url,
                domain=s.domain,
                published_at=s.published_at,
                source_tier=s.source_tier,
                credibility_score=s.credibility_score,
                is_independent=s.is_independent,
                independence_note=s.independence_note,
                provider=s.provider,
            )
            for s in items
        ],
    }


@router.get("/claims/search")
def search_public_claims(
    q: str = Query(..., min_length=2, max_length=200),
    category: Optional[str] = None,
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = (
        db.query(Claim)
        .join(Article, Claim.article_id == Article.id)
        .filter(Article.is_public_sample.is_(True))
        .filter(Claim.simplified_claim.ilike(f"%{q.strip()}%"))
    )
    if category and category != "All":
        query = query.filter(Claim.category == category)

    claims = query.order_by(desc(Claim.created_at)).limit(limit).all()
    return {"total": len(claims), "claims": [serialize_claim(c) for c in claims]}


@router.get("/explorer/categories")
def get_explorer_category_counts(db: Session = Depends(get_db)):
    public_articles = db.query(Article).filter(Article.is_public_sample.is_(True)).all()
    public_claims = (
        db.query(Claim)
        .join(Article, Claim.article_id == Article.id)
        .filter(Article.is_public_sample.is_(True))
        .all()
    )
    art_counts = Counter(a.primary_category for a in public_articles)
    clm_counts = Counter(c.category for c in public_claims)
    return {
        "categories": [
            {
                "category": cat,
                "articles_count": art_counts.get(cat, 0),
                "claims_count": clm_counts.get(cat, 0),
            }
            for cat in CLAIM_CATEGORIES
        ]
    }
