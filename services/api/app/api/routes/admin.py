"""RBAC-protected audit log routes (own events for tailors; global events for admins)."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import require_permission
from app.core.database import get_db
from app.core.security import Permission
from app.models.audit_log import AuditLog
from app.models.user import User
from app.schemas.measurement import AuditLogResponse

router = APIRouter(prefix="/audit-logs", tags=["Audit Logs"])


@router.get("/me", response_model=list[AuditLogResponse])
def list_my_audit_logs(
    limit: int = Query(default=50, ge=1, le=200),
    current_user: User = Depends(require_permission(Permission.AUDIT_READ_OWN)),
    db: Session = Depends(get_db),
) -> list[AuditLogResponse]:
    rows = list(
        db.scalars(
            select(AuditLog)
            .where(AuditLog.user_id == current_user.id)
            .order_by(AuditLog.created_at.desc())
            .limit(limit)
        ).all()
    )
    return [AuditLogResponse.model_validate(r) for r in rows]


@router.get("/all", response_model=list[AuditLogResponse])
def list_all_audit_logs(
    limit: int = Query(default=100, ge=1, le=500),
    _admin_user: User = Depends(require_permission(Permission.AUDIT_READ_ALL)),
    db: Session = Depends(get_db),
) -> list[AuditLogResponse]:
    rows = list(
        db.scalars(select(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit)).all()
    )
    return [AuditLogResponse.model_validate(r) for r in rows]
