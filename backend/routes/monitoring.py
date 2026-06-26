import base64

import cv2
import numpy as np
from fastapi import APIRouter, Depends
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from backend.db import get_db
from backend.models import ViolationEvent
from backend.schemas import MonitoringFrameResponse, ViolationRecordRequest
from backend.services.monitoring_service import FrameMonitor

router = APIRouter(prefix="/monitoring", tags=["monitoring"])
monitor = FrameMonitor()


@router.post("/frame", response_model=MonitoringFrameResponse)
def analyze_frame(image_base64: str) -> dict:
    raw = base64.b64decode(image_base64.split(",")[-1])
    image = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
    result = monitor.analyze(image)
    return result.__dict__


@router.post("/violation")
def record_violation(payload: ViolationRecordRequest, db: Session = Depends(get_db)) -> dict:
    if payload.session_id is None:
        return {"stored": False, "reason": "missing_session_id", "violation_type": payload.violation_type}
    event = ViolationEvent(
        session_id=payload.session_id,
        violation_type=payload.violation_type,
        severity=payload.severity,
        details=payload.details,
        timestamp_ms=payload.timestamp_ms,
    )
    try:
        db.add(event)
        db.commit()
        return {"stored": True, "id": event.id}
    except SQLAlchemyError as exc:
        db.rollback()
        return {"stored": False, "reason": str(exc), "violation_type": payload.violation_type}
