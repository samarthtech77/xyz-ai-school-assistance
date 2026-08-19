from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey, Text, JSON, Enum as SQLEnum
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
import enum

Base = declarative_base()

class RoleEnum(str, enum.Enum):
    STUDENT = "student"
    PARENT = "parent"
    TEACHER = "teacher"
    PRINCIPAL = "principal"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String, nullable=False)
    role = Column(String, nullable=False)  # student, parent, teacher, principal
    custom_id = Column(String, unique=True, index=True)  # STU001, PAR001, TCH001, ADM001
    
    # Optional linked IDs
    student_ref_id = Column(String, nullable=True)
    parent_ref_id = Column(String, nullable=True)
    teacher_ref_id = Column(String, nullable=True)

class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String, unique=True, index=True, nullable=False)  # STU001
    full_name = Column(String, nullable=False)
    class_name = Column(String, nullable=False)  # 10-A, 10-B
    parent_id = Column(String, ForeignKey("parents.parent_id"), nullable=True)  # PAR001
    overall_attendance = Column(Float, default=90.0)

class Parent(Base):
    __tablename__ = "parents"

    id = Column(Integer, primary_key=True, index=True)
    parent_id = Column(String, unique=True, index=True, nullable=False)  # PAR001
    full_name = Column(String, nullable=False)
    email = Column(String, nullable=True)
    phone = Column(String, nullable=True)

class Teacher(Base):
    __tablename__ = "teachers"

    id = Column(Integer, primary_key=True, index=True)
    teacher_id = Column(String, unique=True, index=True, nullable=False)  # TCH001
    full_name = Column(String, nullable=False)
    subject = Column(String, default="Mathematics")
    assigned_class = Column(String, default="10-A")

class AttendanceRecord(Base):
    __tablename__ = "attendance_records"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String, ForeignKey("students.student_id"), nullable=False)
    date_str = Column(String, nullable=False)  # YYYY-MM-DD
    status = Column(String, nullable=False)  # present, absent, late
    marked_by = Column(String, nullable=True)  # TCH001
    updated_at = Column(DateTime, default=datetime.utcnow)

class SupportRequest(Base):
    __tablename__ = "support_requests"

    id = Column(Integer, primary_key=True, index=True)
    request_id = Column(String, unique=True, index=True, nullable=False)  # REQ001
    request_type = Column(String, nullable=False)  # TEACHER_CALL, MANAGEMENT_CALL
    status = Column(String, default="SUBMITTED")  # SUBMITTED, IN_PROGRESS, RESOLVED
    created_by_user_id = Column(String, nullable=False)
    created_by_role = Column(String, nullable=False)
    student_id = Column(String, nullable=True)
    topic = Column(String, nullable=False)
    details = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class ConversationSession(Base):
    __tablename__ = "conversation_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, unique=True, index=True, nullable=False)
    history_json = Column(Text, default="[]")
    updated_at = Column(DateTime, default=datetime.utcnow)

# Engine setup function
from app.config import DATABASE_URL

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)
