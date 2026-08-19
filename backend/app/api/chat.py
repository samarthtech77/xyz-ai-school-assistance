from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.auth import get_db, get_current_user
from app.models.database import User
from app.schemas.schemas import ChatRequest, ChatResponse
from app.ai.ai_pipeline import process_user_chat
from app.ai.memory import ConversationMemoryManager

router = APIRouter(prefix="/api/chat", tags=["AI Chat Assistant APIs"])

@router.post("/message", response_model=ChatResponse)
def send_chat_message_api(
    req: ChatRequest, 
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    result = process_user_chat(
        db=db,
        user=current_user,
        message=req.message,
        language=req.language or "English"
    )
    return ChatResponse(**result)

@router.get("/history")
def get_chat_history_api(
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    return ConversationMemoryManager.get_history(db, current_user.custom_id)

@router.post("/clear")
def clear_chat_history_api(
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    ConversationMemoryManager.clear_history(db, current_user.custom_id)
    return {"success": True, "message": "Conversation memory cleared for current session."}
