from datetime import datetime
from pydantic import BaseModel, Field, conint
from typing import Optional

class CollegeCreate(BaseModel):
    name: str
    domain: Optional[str] = None

class CollegeOut(BaseModel):
    id: str
    name: str
    domain: Optional[str] = None
    class Config:
        from_attributes = True

class StudentCreate(BaseModel):
    college_id: str
    name: str
    email: str
    roll_no: Optional[str] = None

class StudentOut(BaseModel):
    id: str
    college_id: str
    name: str
    email: str
    roll_no: Optional[str] = None
    created_at: datetime
    class Config:
        from_attributes = True

class EventCreate(BaseModel):
    college_id: str
    title: str
    type: str = Field(pattern="^(Workshop|Fest|Seminar|Hackathon|Other)$")
    description: Optional[str] = None
    starts_at: datetime
    ends_at: datetime

class EventOut(BaseModel):
    id: str
    college_id: str
    title: str
    type: str
    description: Optional[str] = None
    starts_at: datetime
    ends_at: datetime
    class Config:
        from_attributes = True

class RegisterIn(BaseModel):
    student_id: str

class AttendanceIn(BaseModel):
    student_id: str
    present: bool = True

class FeedbackIn(BaseModel):
    student_id: str
    rating: conint(ge=1, le=5)
    comment: Optional[str] = None
