from __future__ import annotations

import csv
import io
from collections import Counter
from datetime import datetime, timedelta, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import Response
from sqlalchemy import desc, or_
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, serialize_article_summary, serialize_claim
from app.core.config import get_settings
from app.database.session import get_db
from app.models.models import (
    AnalysisHistory,
    Article,
    AuditLog,
    Claim,
    EvidenceSource,
    VerificationResult,
)
from app.schemas.schemas import (
    BulkDeleteRequest,
    DashboardStatsOut,
    HistoryItemOut,
    PlatformStatsOut,
)

router = APIRouter(tags=["Dashboard, History & Explorer"])


@router.get("/stats/platform", response_model=PlatformStatsOut)
def get_platform_stats(db: Session = Depends(get_db)):
    settings = get_settings()
    total_articles = db.query(Article).count()
    total_claims = db.query(Claim).count()
    verified_claims = (
        db.query(VerificationResult)
        .filter(VerificationResult.verdict.in_(["TRUE", "MOSTLY TRUE", "PARTIALLY TRUE", "MISLEADING", "MOSTLY FALSE", "FALSE"]))
        .count()
    )
    active_sources = db.query(EvidenceSource).count()
    return PlatformStatsOut(
        total_articles_analyzed=total_articles,
        total_claims_checked=total_claims,
        verified_claims_count=verified_claims,
        active_sources_count=active_sources,
        demo_mode=settings.provider_status()["demo_mode"],
    )


@router.get("/system/providers")
def get_system_providers():
    return get_settings().provider_status()


@router.get("/dashboard", response_model=DashboardStatsOut)
def get_user_dashboard(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user_articles = (
        db.query(Article)
        .filter(Article.user_id == current_user.id)
        .order_by(desc(Article.created_at))
        .all()
    )
    article_ids = [a.id for a in user_articles]

    claims = db.query(Claim).filter(Claim.article_id.in_(article_ids)).all() if article_ids else []
    verdict_counts = Counter()
    category_counts = Counter()

    verified_true = 0
    false_cnt = 0
    misleading_cnt = 0
    unverified_cnt = 0

    for c in claims:
        category_counts[c.category] += 1
        v = c.verification_result.verdict if c.verification_result else "UNVERIFIED"
        verdict_counts[v] += 1
        if v in ("TRUE", "MOSTLY TRUE"):
            verified_true += 1
        elif v in ("FALSE", "MOSTLY FALSE"):
            false_cnt += 1
        elif v in ("MISLEADING", "PARTIALLY TRUE"):
            misleading_cnt += 1
        else:
            unverified_cnt += 1

    # Last 7 days trend computed from actual stored DB timestamps
    today = datetime.now(timezone.utc).date()
    weekly_map = {(today - timedelta(days=i)).isoformat(): {"articles": 0, "claims": 0} for i in range(6, -1, -1)}
    for art in user_articles:
        d_str = art.created_at.date().isoformat()
        if d_str in weekly_map:
            weekly_map[d_str]["articles"] += 1
            weekly_map[d_str]["claims"] += len(art.claims)

    weekly_trends = [
        {"date": d[5:], "full_date": d, "articles": vals["articles"], "claims": vals["claims"]}
        for d, vals in weekly_map.items()
    ]

    verdict_distribution = [{"verdict": k, "count": v} for k, v in verdict_counts.items()]
    category_breakdown = [{"category": k, "count": v} for k, v in category_counts.most_common()]

    logs = (
        db.query(AuditLog)
        .filter(AuditLog.user_id == current_user.id)
        .order_by(desc(AuditLog.created_at))
        .limit(8)
        .all()
    )
    recent_activity = [
        {
            "id": l.id,
            "action": l.action,
            "resource_type": l.resource_type,
            "resource_id": l.resource_id,
            "created_at": l.created_at.isoformat(),
            "details": l.details or {},
        }
        for l in logs
    ]

    return DashboardStatsOut(
        total_articles=len(user_articles),
        total_claims=len(claims),
        verified_claims=verified_true,
        false_claims=false_cnt,
        misleading_claims=misleading_cnt,
        unverified_claims=unverified_cnt,
        verdict_distribution=verdict_distribution,
        category_breakdown=category_breakdown,
        weekly_trends=weekly_trends,
        recent_reports=[serialize_article_summary(a) for a in user_articles[:6]],
        recent_activity=recent_activity,
    )


@router.get("/history")
def list_history(
    q: Optional[str] = None,
    category: Optional[str] = None,
    verdict: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    sort: str = Query("latest", pattern="^(latest|oldest)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(AnalysisHistory).filter(AnalysisHistory.user_id == current_user.id)

    if q and q.strip():
        term = f"%{q.strip()}%"
        query = query.filter(AnalysisHistory.title_snapshot.ilike(term))
    if category and category != "All":
        query = query.filter(AnalysisHistory.category_snapshot == category)
    if verdict and verdict != "All":
        query = query.filter(AnalysisHistory.overall_verdict == verdict)
    if date_from:
        try:
            dt_from = datetime.fromisoformat(date_from).replace(tzinfo=timezone.utc)
            query = query.filter(AnalysisHistory.created_at >= dt_from)
        except ValueError:
            pass
    if date_to:
        try:
            dt_to = datetime.fromisoformat(date_to).replace(tzinfo=timezone.utc) + timedelta(days=1)
            query = query.filter(AnalysisHistory.created_at < dt_to)
        except ValueError:
            pass

    total = query.count()
    order_col = desc(AnalysisHistory.created_at) if sort == "latest" else AnalysisHistory.created_at
    items = query.order_by(order_col).offset((page - 1) * page_size).limit(page_size).all()

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "items": [
            HistoryItemOut(
                id=h.id,
                article_id=h.article_id,
                title_snapshot=h.title_snapshot,
                category_snapshot=h.category_snapshot,
                overall_verdict=h.overall_verdict,
                claims_count=h.claims_count,
                verified_true_count=h.verified_true_count,
                false_or_misleading_count=h.false_or_misleading_count,
                unverified_count=h.unverified_count,
                credibility_score=h.credibility_score,
                created_at=h.created_at,
            )
            for h in items
        ],
    }


@router.get("/history/export/csv")
def export_history_csv(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(AnalysisHistory)
        .filter(AnalysisHistory.user_id == current_user.id)
        .order_by(desc(AnalysisHistory.created_at))
        .all()
    )
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        [
            "History ID",
            "Article ID",
            "Title",
            "Category",
            "Overall Verdict",
            "Claims Count",
            "Verified True",
            "False or Misleading",
            "Unverified",
            "Credibility Score",
            "Created At",
        ]
    )
    for r in rows:
        writer.writerow(
            [
                r.id,
                r.article_id,
                r.title_snapshot,
                r.category_snapshot,
                r.overall_verdict,
                r.claims_count,
                r.verified_true_count,
                r.false_or_misleading_count,
                r.unverified_count,
                r.credibility_score,
                r.created_at.isoformat(),
            ]
        )
    return Response(
        content=buf.getvalue().encode("utf-8"),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="truthtrack-history.csv"'},
    )


@router.delete("/history/{history_id}")
def delete_history_entry(
    history_id: str,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    entry = (
        db.query(AnalysisHistory)
        .filter(AnalysisHistory.id == history_id, AnalysisHistory.user_id == current_user.id)
        .first()
    )
    if not entry:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="History record not found.")

    article = db.query(Article).filter(Article.id == entry.article_id, Article.user_id == current_user.id).first()
    db.delete(entry)
    if article and not article.is_public_sample:
        db.delete(article)
    db.commit()
    return {"message": "Report deleted from history."}


@router.post("/history/bulk-delete")
def bulk_delete_history(
    payload: BulkDeleteRequest,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    entries = (
        db.query(AnalysisHistory)
        .filter(AnalysisHistory.user_id == current_user.id, AnalysisHistory.id.in_(payload.ids))
        .all()
    )
    if not entries:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No matching history records found.")

    deleted = 0
    for entry in entries:
        art = db.query(Article).filter(Article.id == entry.article_id, Article.user_id == current_user.id).first()
        db.delete(entry)
        if art and not art.is_public_sample:
            db.delete(art)
        deleted += 1
    db.commit()
    return {"deleted_count": deleted, "message": f"Deleted {deleted} report(s)."}


@router.get("/explorer")
def get_news_explorer(
    q: Optional[str] = None,
    category: Optional[str] = None,
    verdict: Optional[str] = None,
    db: Session = Depends(get_db),
):
    settings = get_settings()
    art_query = db.query(Article).filter(Article.is_public_sample.is_(True))
    if q and q.strip():
        term = f"%{q.strip()}%"
        art_query = art_query.filter(or_(Article.title.ilike(term), Article.summary.ilike(term)))
    if category and category != "All":
        art_query = art_query.filter(Article.primary_category == category)

    articles = art_query.order_by(desc(Article.created_at)).limit(20).all()
    article_summaries = [serialize_article_summary(a) for a in articles]

    if verdict and verdict != "All":
        article_summaries = [a for a in article_summaries if a.overall_verdict == verdict]

    # Public sample claims for disputed & recently verified spotlights
    claim_query = (
        db.query(Claim)
        .join(Article, Claim.article_id == Article.id)
        .filter(Article.is_public_sample.is_(True))
    )
    if q and q.strip():
        term = f"%{q.strip()}%"
        claim_query = claim_query.filter(Claim.simplified_claim.ilike(term))
    if category and category != "All":
        claim_query = claim_query.filter(Claim.category == category)

    public_claims = claim_query.order_by(desc(Claim.created_at)).limit(30).all()

    disputed_claims = [
        serialize_claim(c)
        for c in public_claims
        if c.verification_result and c.verification_result.verdict in ("FALSE", "MOSTLY FALSE", "MISLEADING", "PARTIALLY TRUE")
    ][:6]

    verified_claims = [
        serialize_claim(c)
        for c in public_claims
        if c.verification_result and c.verification_result.verdict in ("TRUE", "MOSTLY TRUE")
    ][:6]

    topic_counts = Counter(c.category for c in public_claims)
    trending_topics = [{"topic": k, "claims_count": v} for k, v in topic_counts.most_common(6)]

    return {
        "demo_mode": settings.provider_status()["demo_mode"],
        "news_provider_configured": bool(settings.NEWS_API_KEY.strip()),
        "articles": article_summaries,
        "disputed_claims": disputed_claims,
        "recently_verified_claims": verified_claims,
        "trending_topics": trending_topics,
    }
