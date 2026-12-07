from __future__ import annotations

import csv
import io
import re
from typing import Optional

from fastapi import APIRouter, Depends
from fastapi.responses import Response
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.api.deps import get_authorized_article, get_current_user, get_optional_user
from app.database.session import get_db
from app.models.models import AnalysisHistory, SavedReport, User
from app.services.report_generation.markdown_reporter import build_markdown_report
from app.services.report_generation.reporter import build_json_report

router = APIRouter(tags=["Extended Report Exports"])


def _build_csv_from_report(report_data: dict) -> str:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        [
            "Claim Code",
            "Category",
            "Importance",
            "Simplified Claim",
            "Verdict",
            "Confidence Level",
            "Confidence Score",
            "Supporting Sources",
            "Contradicting Sources",
            "Explanation",
            "Missing Context",
            "Limitations",
        ]
    )
    for claim in report_data.get("claims", []):
        sup = "; ".join(f"{e['publisher']} ({e['url']})" for e in claim.get("supporting_evidence", []))
        con = "; ".join(f"{e['publisher']} ({e['url']})" for e in claim.get("contradicting_evidence", []))
        writer.writerow(
            [
                claim.get("claim_code", ""),
                claim.get("category", ""),
                claim.get("importance", ""),
                claim.get("simplified_claim", ""),
                claim.get("verdict", ""),
                claim.get("confidence_level", ""),
                claim.get("confidence_score", ""),
                sup,
                con,
                claim.get("explanation", ""),
                claim.get("missing_context", ""),
                claim.get("limitations", ""),
            ]
        )
    return output.getvalue()


@router.get("/articles/{article_id}/report/csv")
def download_report_csv(
    article_id: str,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    article = get_authorized_article(db, article_id, current_user, require_owner=False)
    report_data = build_json_report(article)
    csv_text = _build_csv_from_report(report_data)
    db.add(
        SavedReport(
            user_id=current_user.id if current_user else None,
            article_id=article.id,
            report_format="csv",
            title=article.title,
            payload={"generated_at": report_data["generated_at"]},
        )
    )
    db.commit()
    safe_slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", article.title.lower())[:50].strip("-") or "report"
    return Response(
        content=csv_text.encode("utf-8"),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="truthtrack-{safe_slug}.csv"'},
    )


@router.get("/articles/{article_id}/report/markdown")
def download_report_markdown(
    article_id: str,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    article = get_authorized_article(db, article_id, current_user, require_owner=False)
    report_data = build_json_report(article)
    md_text = build_markdown_report(report_data)
    db.add(
        SavedReport(
            user_id=current_user.id if current_user else None,
            article_id=article.id,
            report_format="markdown",
            title=article.title,
            payload={"generated_at": report_data["generated_at"]},
        )
    )
    db.commit()
    safe_slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", article.title.lower())[:50].strip("-") or "report"
    return Response(
        content=md_text.encode("utf-8"),
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="truthtrack-{safe_slug}.md"'},
    )


@router.get("/history/export/csv")
def export_history_csv(
    current_user: User = Depends(get_current_user),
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
    writer.writerow(["History ID", "Article ID", "Title", "Category", "Overall Verdict", "Claims Count", "Credibility Score", "Created At"])
    for r in rows:
        writer.writerow([r.id, r.article_id, r.title_snapshot, r.category_snapshot, r.overall_verdict, r.claims_count, r.credibility_score, r.created_at.isoformat()])
    return Response(
        content=buf.getvalue().encode("utf-8"),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="truthtrack-history.csv"'},
    )


@router.get("/reports/saved")
def list_saved_reports(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    items = (
        db.query(SavedReport)
        .filter(SavedReport.user_id == current_user.id)
        .order_by(desc(SavedReport.created_at))
        .limit(50)
        .all()
    )
    return {
        "total": len(items),
        "reports": [
            {
                "id": r.id,
                "article_id": r.article_id,
                "report_format": r.report_format,
                "title": r.title,
                "created_at": r.created_at.isoformat(),
            }
            for r in items
        ],
    }
