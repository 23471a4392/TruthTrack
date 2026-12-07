from __future__ import annotations

import csv
import io
from typing import Optional

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.models import AuditLog, User

router = APIRouter(tags=["Audit & Session Telemetry"])


@router.get("/audit-logs")
def list_user_audit_logs(
    action: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(AuditLog).filter(AuditLog.user_id == current_user.id)
    if action and action.strip():
        query = query.filter(AuditLog.action == action.strip())
    total = query.count()
    items = query.order_by(desc(AuditLog.created_at)).offset((page - 1) * page_size).limit(page_size).all()
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "items": [
            {
                "id": log.id,
                "action": log.action,
                "resource_type": log.resource_type,
                "resource_id": log.resource_id,
                "details": log.details or {},
                "created_at": log.created_at.isoformat(),
            }
            for log in items
        ],
    }


@router.get("/audit-logs/export")
def export_user_audit_logs_csv(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    items = db.query(AuditLog).filter(AuditLog.user_id == current_user.id).order_by(desc(AuditLog.created_at)).all()
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["ID", "Action", "Resource Type", "Resource ID", "Created At"])
    for log in items:
        writer.writerow([log.id, log.action, log.resource_type, log.resource_id or "", log.created_at.isoformat()])
    return Response(
        content=buf.getvalue().encode("utf-8"),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="truthtrack-audit-logs.csv"'},
    )


@router.get("/auth/session-info")
def get_session_info(current_user: User = Depends(get_current_user)):
    return {
        "user_id": current_user.id,
        "username": current_user.username,
        "role": current_user.role,
        "created_at": current_user.created_at.isoformat(),
        "last_login_at": current_user.last_login_at.isoformat() if current_user.last_login_at else None,
    }
