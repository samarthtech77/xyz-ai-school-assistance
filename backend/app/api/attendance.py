from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.api.auth import get_db, get_current_user
from app.models.database import User
from app.schemas.schemas import AttendanceMarkRequest, AttendanceMarkResponse
from app.tools.school_tools import (
    get_student_attendance_tool,
    get_child_attendance_tool,
    mark_attendance_tool,
    get_recent_attendance_tool
)

router = APIRouter(prefix="/api", tags=["Attendance APIs"])

@router.get("/students/{student_id}/attendance")
def get_student_attendance_api(
    student_id: str, 
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    res = get_student_attendance_tool(db, current_user, student_id)
    if not res.get("success"):
        raise HTTPException(status_code=res.get("status_code", 403), detail=res.get("error"))
    return res

@router.get("/parents/{parent_id}/child-attendance")
def get_child_attendance_api(
    parent_id: str, 
    student_id: Optional[str] = None, 
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    res = get_child_attendance_tool(db, current_user, parent_id, student_id)
    if not res.get("success"):
        raise HTTPException(status_code=res.get("status_code", 403), detail=res.get("error"))
    return res

@router.get("/attendance/recent")
def get_recent_attendance_api(
    student_id: Optional[str] = None, 
    days: int = Query(7, ge=1, le=30), 
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    res = get_recent_attendance_tool(db, current_user, student_id, f"last_{days}_days")
    if not res.get("success"):
        raise HTTPException(status_code=res.get("status_code", 403), detail=res.get("error"))
    return res

@router.post("/attendance/mark", response_model=AttendanceMarkResponse)
def mark_attendance_api(
    req: AttendanceMarkRequest, 
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    res = mark_attendance_tool(db, current_user, req.student_name_or_id, req.status, req.date)
    if not res.get("success"):
        raise HTTPException(status_code=res.get("status_code", 403), detail=res.get("error"))
    return AttendanceMarkResponse(
        success=True,
        message=res["message"],
        student_id=res["student_id"],
        student_name=res["student_name"],
        date=res["date"],
        status=res["status"]
    )
