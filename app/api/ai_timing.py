from datetime import datetime
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db import get_db
from app.dependencies import require_role
from app.models import LapRecord
from app.services.ai_timing import Detection, TimingEngine

router = APIRouter(prefix="/api/ai", tags=["ai"], dependencies=[Depends(require_role("organiser"))])
engine = TimingEngine()


class DetectionIn(BaseModel):
    session_id: int
    kart_number: str
    timestamp: datetime
    confidence: float
    frame_id: int


@router.post("/detections")
def ingest_detection(payload: DetectionIn, db: Session = Depends(get_db)):
    detection = Detection(
        kart_number=payload.kart_number,
        timestamp=payload.timestamp,
        confidence=payload.confidence,
        frame_id=payload.frame_id,
    )
    filtered = engine.suppress_duplicates([detection])
    if not filtered:
        return {"status": "suppressed"}
    lap_record = LapRecord(
        session_id=payload.session_id,
        kart_number=payload.kart_number,
        lap_time_ms=0,
        confidence=engine.score_confidence(detection),
    )
    db.add(lap_record)
    db.commit()
    db.refresh(lap_record)
    return {"status": "recorded", "lap_record_id": lap_record.id}
