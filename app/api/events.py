from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import schemas
from app.crud import add_audit_log
from app.db import get_db
from app.dependencies import require_role
from app.models import Event

router = APIRouter(prefix="/api/events", tags=["events"])


@router.post("", response_model=schemas.EventOut, dependencies=[Depends(require_role("organiser"))])
def create_event(payload: schemas.EventCreate, db: Session = Depends(get_db)):
    event = Event(name=payload.name, location=payload.location, starts_at=payload.starts_at)
    db.add(event)
    db.commit()
    db.refresh(event)
    add_audit_log(db, actor_id=1, action="create", entity_type="event", entity_id=str(event.id))
    return schemas.EventOut(id=event.id, name=event.name, location=event.location, status=event.status)


@router.get("", response_model=list[schemas.EventOut])
def list_events(db: Session = Depends(get_db)):
    events = db.query(Event).all()
    return [schemas.EventOut(id=event.id, name=event.name, location=event.location, status=event.status) for event in events]
