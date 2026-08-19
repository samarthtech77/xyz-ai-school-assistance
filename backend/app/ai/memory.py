import json
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from app.models.database import ConversationSession

class ConversationMemoryManager:
    """Session-based memory context store for resolving multi-turn dialogue state."""
    
    @staticmethod
    def get_history(db: Session, user_id: str) -> List[Dict[str, Any]]:
        sess = db.query(ConversationSession).filter(ConversationSession.user_id == user_id).first()
        if not sess or not sess.history_json:
            return []
        try:
            return json.loads(sess.history_json)
        except Exception:
            return []

    @staticmethod
    def add_turn(db: Session, user_id: str, user_message: str, ai_response: str, intent: str, entities: Dict[str, Any]):
        sess = db.query(ConversationSession).filter(ConversationSession.user_id == user_id).first()
        history = []
        if sess and sess.history_json:
            try:
                history = json.loads(sess.history_json)
            except Exception:
                history = []
        else:
            sess = ConversationSession(user_id=user_id, history_json="[]")
            db.add(sess)

        history.append({
            "user": user_message,
            "assistant": ai_response,
            "intent": intent,
            "entities": entities
        })

        # Keep last 10 turns max for clean session state
        history = history[-10:]
        sess.history_json = json.dumps(history)
        db.commit()

    @staticmethod
    def clear_history(db: Session, user_id: str):
        sess = db.query(ConversationSession).filter(ConversationSession.user_id == user_id).first()
        if sess:
            sess.history_json = "[]"
            db.commit()

    @staticmethod
    def get_last_context(db: Session, user_id: str) -> Dict[str, Any]:
        history = ConversationMemoryManager.get_history(db, user_id)
        if not history:
            return {}
        
        # Scan backward for recent entities
        context = {}
        for turn in reversed(history):
            ents = turn.get("entities", {})
            if "student" in ents and "student" not in context:
                context["student"] = ents["student"]
            if "status" in ents and "status" not in context:
                context["status"] = ents["status"]
            if "timeframe" in ents and "timeframe" not in context:
                context["timeframe"] = ents["timeframe"]
            if "intent" in turn and "last_intent" not in context:
                context["last_intent"] = turn["intent"]
        return context
