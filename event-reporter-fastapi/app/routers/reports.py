from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from ..database import get_db
from .. import models

router = APIRouter(prefix="/reports", tags=["reports"])

@router.get("/event-popularity")
def event_popularity(college_id: str, db: Session = Depends(get_db)):
    q = (
        db.query(
            models.Event.id.label("event_id"),
            models.Event.title,
            func.count(models.Registration.id).label("registrations")
        )
        .outerjoin(models.Registration, models.Registration.event_id == models.Event.id)
        .filter(models.Event.college_id == college_id)
        .group_by(models.Event.id, models.Event.title)
        .order_by(func.count(models.Registration.id).desc())
    )
    return [dict(event_id=r.event_id, title=r.title, registrations=r.registrations) for r in q.all()]

@router.get("/attendance/{event_id}")
def attendance_pct(event_id: str, db: Session = Depends(get_db)):
    total = db.query(models.Registration).filter_by(event_id=event_id).count()
    if total == 0:
        return {"event_id": event_id, "attendance_pct": 0.0}
    present = (
        db.query(models.Attendance)
        .join(models.Registration, models.Attendance.registration_id == models.Registration.id)
        .filter(models.Registration.event_id == event_id, models.Attendance.present == True)
        .count()
    )
    return {"event_id": event_id, "attendance_pct": (present * 100.0) / total}

@router.get("/feedback/{event_id}")
def avg_feedback(event_id: str, db: Session = Depends(get_db)):
    from sqlalchemy import select
    avg_val = (
        db.query(func.avg(models.Feedback.rating))
        .join(models.Registration, models.Feedback.registration_id == models.Registration.id)
        .filter(models.Registration.event_id == event_id)
        .scalar()
    )
    return {"event_id": event_id, "avg_rating": float(avg_val) if avg_val is not None else None}

@router.get("/student-participation/{student_id}")
def student_participation(student_id: str, db: Session = Depends(get_db)):
    attended = (
        db.query(models.Attendance)
        .join(models.Registration, models.Attendance.registration_id == models.Registration.id)
        .filter(models.Registration.student_id == student_id, models.Attendance.present == True)
        .count()
    )
    return {"student_id": student_id, "attended_events": attended}

@router.get("/top-active-students")
def top_active_students(college_id: str, limit: int = Query(3, ge=1, le=50), db: Session = Depends(get_db)):
    from sqlalchemy import desc
    q = (
        db.query(
            models.Student.id.label("student_id"),
            models.Student.name,
            func.count(models.Attendance.id).label("attended")
        )
        .join(models.Registration, models.Registration.student_id == models.Student.id)
        .join(models.Attendance, models.Attendance.registration_id == models.Registration.id)
        .filter(models.Student.college_id == college_id, models.Attendance.present == True)
        .group_by(models.Student.id, models.Student.name)
        .order_by(desc("attended"))
        .limit(limit)
    )
    return [dict(student_id=r.student_id, name=r.name, attended=r.attended) for r in q.all()]
