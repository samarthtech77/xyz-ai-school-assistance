from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class UserInfo(BaseModel):
    user_id: str
    username: str
    full_name: str
    role: str
    custom_id: str
    student_id: Optional[str] = None
    parent_id: Optional[str] = None
    teacher_id: Optional[str] = None

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserInfo

class LoginRequest(BaseModel):
    custom_id: str  # STU001, PAR001, TCH001, ADM001

class AttendanceRecordSchema(BaseModel):
    date: str
    status: str
    marked_by: Optional[str] = None

class AttendanceSummarySchema(BaseModel):
    student_id: str
    student_name: str
    class_name: str
    overall_percentage: float
    recent_records: List[AttendanceRecordSchema] = []

class AttendanceMarkRequest(BaseModel):
    student_name_or_id: str
    status: str  # present, absent, late
    date: Optional[str] = "today"

class AttendanceMarkResponse(BaseModel):
    success: bool
    message: str
    student_id: str
    student_name: str
    date: str
    status: str

class SchoolAnalyticsSchema(BaseModel):
    total_students: int
    overall_attendance_percentage: float
    class_wise: Dict[str, float]
    recent_trend: List[Dict[str, Any]]

class SupportRequestCreate(BaseModel):
    request_type: str  # TEACHER_CALL | MANAGEMENT_CALL
    topic: str
    details: Optional[str] = None
    student_id: Optional[str] = None

class SupportRequestResponse(BaseModel):
    request_id: str
    request_type: str
    status: str
    created_by: str
    message: str
    created_at: str

class PipelineLogTrace(BaseModel):
    step: str
    details: str
    status: str = "SUCCESS"  # SUCCESS, WARNING, DENIED, BLOCKED

class ChatRequest(BaseModel):
    message: str
    language: Optional[str] = "English"

class ChatResponse(BaseModel):
    response: str
    intent: str
    entities: Dict[str, Any]
    persona_applied: str
    authorization: Dict[str, Any]
    tool_executed: Optional[str] = None
    tool_result: Optional[Dict[str, Any]] = None
    escalation_offered: bool = False
    escalation_type: Optional[str] = None
    pipeline_trace: List[PipelineLogTrace] = []
