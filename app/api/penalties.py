from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import schemas
from app.crud import add_audit_log
from app.db import get_db
from app.dependencies import require_role
from app.models import Penalty

router = APIRouter(prefix="/api/penalties", tags=["penalties"])


@router.post("", dependencies=[Depends(require_role("organiser"))])
def add_penalty(payload: schemas.PenaltyCreate, db: Session = Depends(get_db)):
    penalty = Penalty(
        session_id=payload.session_id,
        user_id=payload.user_id,
        reason=payload.reason,
        penalty_ms=payload.penalty_ms,
    )
    db.add(penalty)
    db.commit()
    db.refresh(penalty)
    add_audit_log(db, actor_id=1, action="penalty", entity_type="session", entity_id=str(payload.session_id))
    return {"status": "created", "penalty_id": penalty.id}
