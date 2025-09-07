from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas

router = APIRouter(prefix="", tags=["admin"])

@router.post("/colleges", response_model=schemas.CollegeOut)
def create_college(payload: schemas.CollegeCreate, db: Session = Depends(get_db)):
    c = models.College(name=payload.name, domain=payload.domain)
    db.add(c)
    db.commit()
    db.refresh(c)
    return c

@router.post("/students", response_model=schemas.StudentOut)
def create_student(payload: schemas.StudentCreate, db: Session = Depends(get_db)):
    college = db.get(models.College, payload.college_id)
    if not college:
        raise HTTPException(400, "Invalid college_id")
    st = models.Student(
        college_id=payload.college_id,
        name=payload.name,
        email=payload.email,
        roll_no=payload.roll_no
    )
    db.add(st)
    db.commit()
    db.refresh(st)
    return st
