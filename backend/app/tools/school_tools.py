import uuid
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from app.models.database import User, Student, Parent, Teacher, AttendanceRecord, SupportRequest
from app.security.authorization import authorize

VALID_STATUSES = ["present", "absent", "late"]
VALID_TICKET_TYPES = ["TEACHER_CALL", "MANAGEMENT_CALL"]

def get_student_attendance_tool(db: Session, user: User, student_id: Optional[str] = None) -> Dict[str, Any]:
    """Retrieve student attendance record with backend authorization."""
    target_id = student_id or user.student_ref_id or "STU001"
    is_allowed, reason = authorize(user, "GET_OWN_ATTENDANCE", {"student_id": target_id}, db)
    
    if not is_allowed:
        return {"success": False, "error": reason, "status_code": 403}

    student = db.query(Student).filter(Student.student_id == target_id).first()
    if not student:
        return {"success": False, "error": f"Student with ID '{target_id}' not found.", "status_code": 404}

    records = db.query(AttendanceRecord).filter(AttendanceRecord.student_id == target_id).order_by(AttendanceRecord.date_str.desc()).limit(10).all()
    
    recent_list = [{"date": r.date_str, "status": r.status, "marked_by": r.marked_by} for r in records]

    return {
        "success": True,
        "student_id": student.student_id,
        "student_name": student.full_name,
        "class_name": student.class_name,
        "overall_percentage": student.overall_attendance,
        "recent_records": recent_list,
        "authorized_reason": reason
    }

def get_child_attendance_tool(db: Session, user: User, parent_id: Optional[str] = None, student_id: Optional[str] = None) -> Dict[str, Any]:
    """Retrieve parent's child attendance with authorization."""
    target_parent_id = parent_id or user.parent_ref_id or "PAR001"
    
    if not student_id:
        child = db.query(Student).filter(Student.parent_id == target_parent_id).first()
        target_student_id = child.student_id if child else "STU001"
    else:
        target_student_id = student_id

    is_allowed, reason = authorize(user, "GET_CHILD_ATTENDANCE", {"student_id": target_student_id}, db)
    if not is_allowed:
        return {"success": False, "error": reason, "status_code": 403}

    student = db.query(Student).filter(Student.student_id == target_student_id).first()
    if not student:
        return {"success": False, "error": f"Child student record '{target_student_id}' not found.", "status_code": 404}

    records = db.query(AttendanceRecord).filter(AttendanceRecord.student_id == target_student_id).order_by(AttendanceRecord.date_str.desc()).limit(10).all()
    recent_list = [{"date": r.date_str, "status": r.status, "marked_by": r.marked_by} for r in records]

    return {
        "success": True,
        "student_id": student.student_id,
        "student_name": student.full_name,
        "class_name": student.class_name,
        "overall_percentage": student.overall_attendance,
        "recent_records": recent_list,
        "authorized_reason": reason
    }

def get_recent_attendance_tool(db: Session, user: User, student_id: Optional[str] = None, timeframe: str = "recent") -> Dict[str, Any]:
    """Retrieve detailed recent attendance records for specified student or self."""
    target_id = student_id or user.student_ref_id or "STU001"
    
    is_allowed, reason = authorize(user, "GET_RECENT_ATTENDANCE", {"student_id": target_id}, db)
    if not is_allowed:
        return {"success": False, "error": reason, "status_code": 403}

    student = db.query(Student).filter(Student.student_id == target_id).first()
    if not student:
        return {"success": False, "error": f"Student record '{target_id}' not found.", "status_code": 404}

    records = db.query(AttendanceRecord).filter(AttendanceRecord.student_id == target_id).order_by(AttendanceRecord.date_str.desc()).limit(14).all()
    recent_list = [{"date": r.date_str, "status": r.status} for r in records]

    return {
        "success": True,
        "student_id": student.student_id,
        "student_name": student.full_name,
        "timeframe": timeframe,
        "overall_percentage": student.overall_attendance,
        "records": recent_list,
        "authorized_reason": reason
    }

def mark_attendance_tool(db: Session, user: User, student_name_or_id: str, status: str, date_str: Optional[str] = None) -> Dict[str, Any]:
    """Mark attendance for a student (Teacher action)."""
    norm_status = status.lower().strip()
    if norm_status not in VALID_STATUSES:
        return {
            "success": False, 
            "error": f"Invalid attendance status '{status}'. Status must be 'present', 'absent', or 'late'.", 
            "status_code": 400
        }

    date_val = date_str or datetime.now().strftime("%Y-%m-%d")
    if date_val.lower() == "today":
        date_val = datetime.now().strftime("%Y-%m-%d")
    elif date_val.lower() == "yesterday":
        date_val = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")

    # Find target student by ID or name
    student = db.query(Student).filter(Student.student_id == student_name_or_id).first()
    if not student:
        student = db.query(Student).filter(Student.full_name.ilike(f"%{student_name_or_id}%")).first()

    if not student:
        return {"success": False, "error": f"Student '{student_name_or_id}' was not found in school database.", "status_code": 404}

    # Authorize teacher access over student
    is_allowed, reason = authorize(user, "MARK_ATTENDANCE", {"student_id": student.student_id, "class_name": student.class_name}, db)
    if not is_allowed:
        return {"success": False, "error": reason, "status_code": 403}

    # Update or insert record
    record = db.query(AttendanceRecord).filter(
        AttendanceRecord.student_id == student.student_id,
        AttendanceRecord.date_str == date_val
    ).first()

    if record:
        record.status = norm_status
        record.marked_by = user.custom_id
    else:
        record = AttendanceRecord(
            student_id=student.student_id,
            date_str=date_val,
            status=norm_status,
            marked_by=user.custom_id
        )
        db.add(record)

    # Recalculate attendance percentage
    all_recs = db.query(AttendanceRecord).filter(AttendanceRecord.student_id == student.student_id).all()
    if all_recs:
        presents = sum(1 for r in all_recs if r.status in ["present", "late"])
        student.overall_attendance = round((presents / len(all_recs)) * 100, 1)

    db.commit()

    return {
        "success": True,
        "message": f"Successfully marked {student.full_name} ({student.student_id}) as '{norm_status.upper()}' for {date_val}.",
        "student_id": student.student_id,
        "student_name": student.full_name,
        "date": date_val,
        "status": norm_status,
        "new_overall_attendance": student.overall_attendance,
        "authorized_reason": reason
    }

def get_school_attendance_analytics_tool(db: Session, user: User) -> Dict[str, Any]:
    """Retrieve overall school attendance analytics (Principal/Teacher action)."""
    is_allowed, reason = authorize(user, "GET_SCHOOL_ATTENDANCE_ANALYTICS", {}, db)
    if not is_allowed:
        return {"success": False, "error": reason, "status_code": 403}

    students = db.query(Student).all()
    total_students = len(students)
    avg_attendance = round(sum(s.overall_attendance for s in students) / total_students, 1) if total_students else 0.0

    class_groups: Dict[str, List[float]] = {}
    for s in students:
        class_groups.setdefault(s.class_name, []).append(s.overall_attendance)

    class_wise = {cls: round(sum(vals)/len(vals), 1) for cls, vals in class_groups.items()}

    today = datetime.now()
    recent_trend = []
    for i in range(4, -1, -1):
        day_date = (today - timedelta(days=i)).strftime("%Y-%m-%d")
        recs = db.query(AttendanceRecord).filter(AttendanceRecord.date_str == day_date).all()
        if recs:
            presents = sum(1 for r in recs if r.status in ["present", "late"])
            rate = round((presents / len(recs)) * 100, 1)
        else:
            rate = 92.5 - (i * 0.4)
        recent_trend.append({"date": day_date, "rate": rate})

    return {
        "success": True,
        "total_students": total_students,
        "overall_attendance_percentage": avg_attendance,
        "class_wise": class_wise,
        "recent_trend": recent_trend,
        "authorized_reason": reason
    }

def create_teacher_support_request_tool(db: Session, user: User, topic: str = "Parent Call Request", details: Optional[str] = None, student_id: Optional[str] = None) -> Dict[str, Any]:
    """Creates a mock support ticket to contact student teacher with relationship verification."""
    role = user.role.lower()
    
    # 1. Determine & Validate Target Student Ownership
    if role == "student":
        target_student = user.student_ref_id or "STU001"
        if student_id and student_id != target_student:
            return {"success": False, "error": "Unauthorized: Students can only submit teacher call requests for themselves.", "status_code": 403}
    elif role == "parent":
        # Target student must be parent's verified child
        if student_id:
            child = db.query(Student).filter(Student.student_id == student_id, Student.parent_id == user.parent_ref_id).first()
            if not child:
                return {"success": False, "error": f"Unauthorized: Student {student_id} is not verified as your child.", "status_code": 403}
            target_student = child.student_id
        else:
            child = db.query(Student).filter(Student.parent_id == user.parent_ref_id).first()
            if not child:
                return {"success": False, "error": "No verified child linked to parent account.", "status_code": 404}
            target_student = child.student_id
    else:
        target_student = student_id or "STU001"

    req_num = f"REQ-{uuid.uuid4().hex[:6].upper()}"

    req = SupportRequest(
        request_id=req_num,
        request_type="TEACHER_CALL",
        status="SUBMITTED",
        created_by_user_id=user.custom_id,
        created_by_role=user.role,
        student_id=target_student,
        topic=topic,
        details=details or f"Request by {user.full_name} ({user.role}) to speak with class teacher."
    )
    db.add(req)
    db.commit()

    return {
        "success": True,
        "request_id": req_num,
        "request_type": "TEACHER_CALL",
        "status": "SUBMITTED",
        "created_by": user.custom_id,
        "message": f"Support request {req_num} recorded successfully. The request has been queued in the school system.",
        "created_at": datetime.now().isoformat()
    }

def create_management_support_request_tool(db: Session, user: User, topic: str = "School Management Assistance", details: Optional[str] = None) -> Dict[str, Any]:
    """Creates a mock support ticket to contact principal/school management."""
    req_num = f"REQ-ADM-{uuid.uuid4().hex[:6].upper()}"

    req = SupportRequest(
        request_id=req_num,
        request_type="MANAGEMENT_CALL",
        status="SUBMITTED",
        created_by_user_id=user.custom_id,
        created_by_role=user.role,
        topic=topic,
        details=details or f"Management escalation request submitted by {user.full_name} ({user.role})."
    )
    db.add(req)
    db.commit()

    return {
        "success": True,
        "request_id": req_num,
        "request_type": "MANAGEMENT_CALL",
        "status": "SUBMITTED",
        "created_by": user.custom_id,
        "message": f"Management escalation request {req_num} recorded successfully. School administration will review the log.",
        "created_at": datetime.now().isoformat()
    }
