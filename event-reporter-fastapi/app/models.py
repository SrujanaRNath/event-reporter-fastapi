import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, Boolean, ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .database import Base

def uuid_str() -> str:
    return str(uuid.uuid4())

class College(Base):
    __tablename__ = "college"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=uuid_str)
    name: Mapped[str] = mapped_column(String, nullable=False)
    domain: Mapped[str] = mapped_column(String, nullable=True)

    students = relationship("Student", back_populates="college", cascade="all, delete-orphan")
    events = relationship("Event", back_populates="college", cascade="all, delete-orphan")

class Student(Base):
    __tablename__ = "student"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=uuid_str)
    college_id: Mapped[str] = mapped_column(String, ForeignKey("college.id"), nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)
    email: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    roll_no: Mapped[str] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    college = relationship("College", back_populates="students")
    registrations = relationship("Registration", back_populates="student", cascade="all, delete-orphan")

class Event(Base):
    __tablename__ = "event"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=uuid_str)
    college_id: Mapped[str] = mapped_column(String, ForeignKey("college.id"), nullable=False)
    title: Mapped[str] = mapped_column(String, nullable=False)
    type: Mapped[str] = mapped_column(String, nullable=False)  # Workshop|Fest|Seminar|Hackathon|Other
    description: Mapped[str] = mapped_column(String, nullable=True)
    starts_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    ends_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    college = relationship("College", back_populates="events")
    registrations = relationship("Registration", back_populates="event", cascade="all, delete-orphan")

class Registration(Base):
    __tablename__ = "registration"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=uuid_str)
    student_id: Mapped[str] = mapped_column(String, ForeignKey("student.id"), nullable=False)
    event_id: Mapped[str] = mapped_column(String, ForeignKey("event.id"), nullable=False)
    registered_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    student = relationship("Student", back_populates="registrations")
    event = relationship("Event", back_populates="registrations")
    attendance = relationship("Attendance", back_populates="registration", uselist=False, cascade="all, delete-orphan")
    feedback = relationship("Feedback", back_populates="registration", uselist=False, cascade="all, delete-orphan")

    __table_args__ = (UniqueConstraint("student_id", "event_id", name="uq_student_event"),)

class Attendance(Base):
    __tablename__ = "attendance"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=uuid_str)
    registration_id: Mapped[str] = mapped_column(String, ForeignKey("registration.id"), unique=True, nullable=False)
    present: Mapped[bool] = mapped_column(Boolean, default=True)
    marked_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    registration = relationship("Registration", back_populates="attendance")

class Feedback(Base):
    __tablename__ = "feedback"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=uuid_str)
    registration_id: Mapped[str] = mapped_column(String, ForeignKey("registration.id"), unique=True, nullable=False)
    rating: Mapped[int] = mapped_column(Integer, nullable=False)
    comment: Mapped[str] = mapped_column(String, nullable=True)
    submitted_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    registration = relationship("Registration", back_populates="feedback")
