from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import schemas
from app.db import get_db
from app.dependencies import require_role
from app.models import AuditLog

router = APIRouter(prefix="/api/audit", tags=["audit"], dependencies=[Depends(require_role("organiser"))])


@router.get("", response_model=list[schemas.AuditOut])
def list_audit_logs(db: Session = Depends(get_db)):
    logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(100).all()
    return [
        schemas.AuditOut(
            id=log.id,
            action=log.action,
            entity_type=log.entity_type,
            entity_id=log.entity_id,
            created_at=log.created_at,
        )
        for log in logs
    ]
