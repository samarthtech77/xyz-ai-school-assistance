from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.auth import get_db, get_current_user
from app.models.database import User, SupportRequest
from app.schemas.schemas import SupportRequestCreate, SupportRequestResponse
from app.tools.school_tools import (
    create_teacher_support_request_tool,
    create_management_support_request_tool
)

router = APIRouter(prefix="/api/support", tags=["Human Escalation APIs"])

@router.post("/teacher", response_model=SupportRequestResponse)
def create_teacher_support_api(
    req: SupportRequestCreate, 
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    if req.request_type and req.request_type != "TEACHER_CALL":
        raise HTTPException(status_code=400, detail="Invalid request_type for teacher call endpoint. Expected 'TEACHER_CALL'.")
    
    res = create_teacher_support_request_tool(
        db, current_user, req.topic, req.details, req.student_id
    )
    if not res.get("success"):
        raise HTTPException(status_code=res.get("status_code", 403), detail=res.get("error"))

    return SupportRequestResponse(
        request_id=res["request_id"],
        request_type=res["request_type"],
        status=res["status"],
        created_by=res["created_by"],
        message=res["message"],
        created_at=res["created_at"]
    )

@router.post("/management", response_model=SupportRequestResponse)
def create_management_support_api(
    req: SupportRequestCreate, 
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    if req.request_type and req.request_type != "MANAGEMENT_CALL":
        raise HTTPException(status_code=400, detail="Invalid request_type for management call endpoint. Expected 'MANAGEMENT_CALL'.")

    res = create_management_support_request_tool(
        db, current_user, req.topic, req.details
    )
    if not res.get("success"):
        raise HTTPException(status_code=res.get("status_code", 403), detail=res.get("error"))

    return SupportRequestResponse(
        request_id=res["request_id"],
        request_type=res["request_type"],
        status=res["status"],
        created_by=res["created_by"],
        message=res["message"],
        created_at=res["created_at"]
    )

@router.get("/requests")
def list_support_requests_api(
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    # Restricted to Principal / Management role only
    if current_user.role.lower() != "principal":
        raise HTTPException(status_code=403, detail="Unauthorized: Support request listing is restricted to Principal/Management users.")
    
    recs = db.query(SupportRequest).order_by(SupportRequest.created_at.desc()).all()
    return [
        {
            "request_id": r.request_id,
            "request_type": r.request_type,
            "status": r.status,
            "created_by": r.created_by_user_id,
            "role": r.created_by_role,
            "topic": r.topic,
            "created_at": r.created_at.isoformat()
        }
        for r in recs
    ]
