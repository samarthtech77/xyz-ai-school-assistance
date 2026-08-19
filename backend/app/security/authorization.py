from typing import Tuple, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.models.database import User, Student, Teacher, Parent

def authorize(
    user: User, 
    action: str, 
    resource: Optional[Dict[str, Any]] = None, 
    db: Session = None
) -> Tuple[bool, str]:
    """
    Core Authorization Engine:
    Validates user role, action requested, resource scope, and backend relationships.
    Returns (is_allowed: bool, reason: str).
    The LLM is NEVER the authority for permissions.
    """
    if not user:
        return False, "Unauthenticated user session."

    role = user.role.lower()
    resource = resource or {}
    target_student_id = resource.get("student_id")
    target_class = resource.get("class_name")

    # 1. GET_OWN_ATTENDANCE
    if action == "GET_OWN_ATTENDANCE":
        if role != "student":
            return False, f"Action GET_OWN_ATTENDANCE is intended for students, but user role is '{role}'."
        if target_student_id and target_student_id != user.student_ref_id:
            return False, f"Unauthorized: Student {user.custom_id} cannot access private attendance of student {target_student_id}."
        return True, "Authorized: Student viewing own attendance."

    # 2. GET_CHILD_ATTENDANCE
    elif action in ["GET_CHILD_ATTENDANCE", "GET_RECENT_ATTENDANCE"]:
        if role == "parent":
            if not target_student_id:
                # Default to parent's primary child
                student = db.query(Student).filter(Student.parent_id == user.parent_ref_id).first() if db else None
                if student:
                    return True, f"Authorized: Parent {user.custom_id} viewing attendance for child {student.student_id}."
                return False, "No linked child found for parent account."
            
            # Verify relationship in DB
            if db:
                child = db.query(Student).filter(Student.student_id == target_student_id, Student.parent_id == user.parent_ref_id).first()
                if not child:
                    return False, f"Unauthorized: Student {target_student_id} is not verified as a child of parent {user.custom_id}."
                return True, f"Authorized: Parent verified relationship with student {target_student_id}."
            return True, "Authorized parent access."
        
        elif role == "student":
            # Student trying to use parent action or access another student
            if target_student_id and target_student_id != user.student_ref_id:
                return False, f"Unauthorized: Students are strictly forbidden from retrieving private records of other students ({target_student_id})."
            return True, "Authorized: Student accessing own attendance records."
        
        elif role in ["teacher", "principal"]:
            return True, f"Authorized: {role.capitalize()} access to student attendance records."

        return False, f"Unauthorized role '{role}' for attendance access."

    # 3. MARK_ATTENDANCE
    elif action == "MARK_ATTENDANCE":
        if role != "teacher":
            return False, f"Unauthorized: Only verified teachers can mark attendance. User role is '{role}'."
        
        if db and target_student_id:
            student = db.query(Student).filter(Student.student_id == target_student_id).first()
            if not student:
                # Try finding by name
                student = db.query(Student).filter(Student.full_name.ilike(f"%{target_student_id}%")).first()
            
            if student:
                teacher = db.query(Teacher).filter(Teacher.teacher_id == user.teacher_ref_id).first()
                if teacher and teacher.assigned_class != student.class_name:
                    return False, f"Unauthorized: Teacher {user.custom_id} (Class {teacher.assigned_class}) cannot mark attendance for student {student.full_name} in Class {student.class_name}."
        
        return True, "Authorized: Teacher permitted to mark attendance for assigned class."

    # 4. GET_SCHOOL_ATTENDANCE_ANALYTICS
    elif action == "GET_SCHOOL_ATTENDANCE_ANALYTICS":
        if role not in ["principal", "teacher"]:
            return False, f"Unauthorized: Management-level school analytics are restricted to Principal and Management staff. Role '{role}' denied."
        return True, f"Authorized: Management analytics access granted to {role}."

    # 5. CREATE_SUPPORT_REQUEST
    elif action == "CREATE_SUPPORT_REQUEST":
        return True, "Authorized: Support request creation allowed for all roles."

    # Default fallback
    return False, f"Action '{action}' is not authorized for role '{role}'."
