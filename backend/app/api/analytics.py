from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api.auth import get_db, get_current_user
from app.models.database import User
from app.tools.school_tools import get_school_attendance_analytics_tool

router = APIRouter(prefix="/api/analytics", tags=["Analytics APIs"])

@router.get("/attendance")
def get_attendance_analytics_api(
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    res = get_school_attendance_analytics_tool(db, current_user)
    if not res.get("success"):
        raise HTTPException(status_code=res.get("status_code", 403), detail=res.get("error"))
    return res
