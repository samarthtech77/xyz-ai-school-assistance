from datetime import datetime, timedelta
import random
from sqlalchemy.orm import Session
from app.models.database import SessionLocal, init_db, User, Student, Parent, Teacher, AttendanceRecord, SupportRequest

def seed_database():
    init_db()
    db: Session = SessionLocal()

    # Clear existing data for fresh seed
    db.query(AttendanceRecord).delete()
    db.query(SupportRequest).delete()
    db.query(User).delete()
    db.query(Student).delete()
    db.query(Parent).delete()
    db.query(Teacher).delete()
    db.commit()

    # 1. Parents
    p1 = Parent(parent_id="PAR001", full_name="Priya Sharma", email="priya.sharma@example.com", phone="+91 98765 43210")
    p2 = Parent(parent_id="PAR002", full_name="Rajesh Singh", email="rajesh.singh@example.com", phone="+91 98765 43211")
    p3 = Parent(parent_id="PAR003", full_name="Sunita Kumar", email="sunita.kumar@example.com", phone="+91 98765 43212")
    db.add_all([p1, p2, p3])
    db.commit()

    # 2. Students
    s1 = Student(student_id="STU001", full_name="Aarav Sharma", class_name="10-A", parent_id="PAR001", overall_attendance=91.2)
    s2 = Student(student_id="STU002", full_name="Meera Singh", class_name="10-A", parent_id="PAR002", overall_attendance=95.0)
    s3 = Student(student_id="STU003", full_name="Rahul Kumar", class_name="10-A", parent_id="PAR003", overall_attendance=84.5)
    s4 = Student(student_id="STU004", full_name="Ananya Patel", class_name="10-B", parent_id=None, overall_attendance=92.8)
    s5 = Student(student_id="STU005", full_name="Kabir Joshi", class_name="10-B", parent_id=None, overall_attendance=88.4)
    db.add_all([s1, s2, s3, s4, s5])
    db.commit()

    # 3. Teachers
    t1 = Teacher(teacher_id="TCH001", full_name="Rahul Verma", subject="Mathematics", assigned_class="10-A")
    t2 = Teacher(teacher_id="TCH002", full_name="Anita Desai", subject="Science", assigned_class="10-B")
    db.add_all([t1, t2])
    db.commit()

    # 4. User Accounts (Demo Users)
    u_stu = User(username="aarav", full_name="Aarav Sharma", role="student", custom_id="STU001", student_ref_id="STU001")
    u_par = User(username="priya", full_name="Priya Sharma", role="parent", custom_id="PAR001", parent_ref_id="PAR001")
    u_tch = User(username="rahul_teacher", full_name="Rahul Verma", role="teacher", custom_id="TCH001", teacher_ref_id="TCH001")
    u_adm = User(username="anjali", full_name="Anjali Mehta", role="principal", custom_id="ADM001")
    db.add_all([u_stu, u_par, u_tch, u_adm])
    db.commit()

    # 5. Seed Attendance Records for 14 days
    today = datetime.now()
    students = [s1, s2, s3, s4, s5]
    
    for student in students:
        for i in range(14):
            day_date = (today - timedelta(days=i)).strftime("%Y-%m-%d")
            # STU001 absent on 3rd day, STU003 absent on 2nd and 5th day
            if student.student_id == "STU001" and i in [3, 8]:
                status = "absent"
            elif student.student_id == "STU003" and i in [1, 5, 9]:
                status = "absent"
            else:
                status = "present"

            rec = AttendanceRecord(
                student_id=student.student_id,
                date_str=day_date,
                status=status,
                marked_by="TCH001" if student.class_name == "10-A" else "TCH002"
            )
            db.add(rec)

    db.commit()
    db.close()
    print("Database successfully seeded with realistic school mock data!")

if __name__ == "__main__":
    seed_database()
