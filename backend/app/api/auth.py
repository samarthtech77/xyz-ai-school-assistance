from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from jose import jwt, JWTError

from app.models.database import SessionLocal, User
from app.schemas.schemas import TokenResponse, LoginRequest, UserInfo
from app.config import SECRET_KEY, ALGORITHM

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_access_token(data: dict) -> str:
    return jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(authorization: str = Header(None), db: Session = Depends(get_db)) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Not authenticated. Bearer token missing.")
    try:
        token = authorization.replace("Bearer ", "").strip()
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        custom_id: str = payload.get("sub")
        if not custom_id:
            raise HTTPException(status_code=401, detail="Invalid token payload.")
        user = db.query(User).filter(User.custom_id == custom_id).first()
        if not user:
            raise HTTPException(status_code=401, detail="Authenticated user no longer exists.")
        return user
    except JWTError:
        raise HTTPException(status_code=401, detail="Could not validate credentials or token expired.")

@router.post("/login", response_model=TokenResponse)
def login_demo(req: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.custom_id == req.custom_id.upper()).first()
    if not user:
        raise HTTPException(status_code=404, detail=f"Demo user '{req.custom_id}' not found.")
    
    token = create_access_token({"sub": user.custom_id, "role": user.role})
    
    user_info = UserInfo(
        user_id=str(user.id),
        username=user.username,
        full_name=user.full_name,
        role=user.role,
        custom_id=user.custom_id,
        student_id=user.student_ref_id,
        parent_id=user.parent_ref_id,
        teacher_id=user.teacher_ref_id
    )
    return TokenResponse(access_token=token, user=user_info)

@router.get("/me", response_model=UserInfo)
def get_me(current_user: User = Depends(get_current_user)):
    return UserInfo(
        user_id=str(current_user.id),
        username=current_user.username,
        full_name=current_user.full_name,
        role=current_user.role,
        custom_id=current_user.custom_id,
        student_id=current_user.student_ref_id,
        parent_id=current_user.parent_ref_id,
        teacher_id=current_user.teacher_ref_id
    )

@router.get("/demo-accounts")
def get_demo_accounts(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return [
        {
            "custom_id": u.custom_id,
            "full_name": u.full_name,
            "role": u.role,
            "username": u.username
        }
        for u in users
    ]
