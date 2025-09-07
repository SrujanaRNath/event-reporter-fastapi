from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas
from datetime import datetime

router = APIRouter(prefix="/events", tags=["events"])

@router.post("", response_model=schemas.EventOut)
def create_event(payload: schemas.EventCreate, db: Session = Depends(get_db)):
    # Validate college
    college = db.get(models.College, payload.college_id)
    if not college:
        raise HTTPException(400, "Invalid college_id")
    ev = models.Event(
        college_id=payload.college_id,
        title=payload.title,
        type=payload.type,
        description=payload.description,
        starts_at=payload.starts_at,
        ends_at=payload.ends_at
    )
    db.add(ev)
    db.commit()
    db.refresh(ev)
    return ev

@router.post("/{event_id}/register")
def register_student(event_id: str, payload: schemas.RegisterIn, db: Session = Depends(get_db)):
    ev = db.get(models.Event, event_id)
    st = db.get(models.Student, payload.student_id)
    if not ev or not st:
        raise HTTPException(400, "Invalid event_id or student_id")
    if ev.college_id != st.college_id:
        raise HTTPException(400, "Student and Event must belong to same college")
    existing = db.query(models.Registration).filter_by(student_id=st.id, event_id=ev.id).first()
    if existing:
        raise HTTPException(409, "Already registered")
    reg = models.Registration(student_id=st.id, event_id=ev.id)
    db.add(reg)
    db.commit()
    return {"message": "registered", "registration_id": reg.id}

@router.post("/{event_id}/attendance")
def mark_attendance(event_id: str, payload: schemas.AttendanceIn, db: Session = Depends(get_db)):
    ev = db.get(models.Event, event_id)
    st = db.get(models.Student, payload.student_id)
    if not ev or not st:
        raise HTTPException(400, "Invalid event_id or student_id")
    reg = db.query(models.Registration).filter_by(student_id=st.id, event_id=ev.id).first()
    if not reg:
        raise HTTPException(400, "Student is not registered for this event")
    if reg.attendance:
        reg.attendance.present = payload.present
        reg.attendance.marked_at = datetime.utcnow()
    else:
        from ..models import Attendance
        att = Attendance(registration_id=reg.id, present=payload.present)
        db.add(att)
    db.commit()
    return {"message": "attendance_marked"}

@router.post("/{event_id}/feedback")
def submit_feedback(event_id: str, payload: schemas.FeedbackIn, db: Session = Depends(get_db)):
    ev = db.get(models.Event, event_id)
    st = db.get(models.Student, payload.student_id)
    if not ev or not st:
        raise HTTPException(400, "Invalid event_id or student_id")
    reg = db.query(models.Registration).filter_by(student_id=st.id, event_id=ev.id).first()
    if not reg:
        raise HTTPException(400, "Student is not registered for this event")
    if reg.feedback:
        raise HTTPException(409, "Feedback already submitted")
    from ..models import Feedback
    fb = Feedback(registration_id=reg.id, rating=payload.rating, comment=payload.comment)
    db.add(fb)
    db.commit()
    return {"message": "feedback_submitted"}
