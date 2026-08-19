from typing import Dict, Any, List, Tuple
from sqlalchemy.orm import Session

from app.models.database import User
from app.security.guardrails import evaluate_guardrails
from app.security.authorization import authorize
from app.ai.intent_parser import classify_intent
from app.ai.entity_extractor import extract_entities
from app.ai.memory import ConversationMemoryManager
from app.ai.personas import get_persona_config
from app.ai.llm_engine import generate_natural_response
from app.tools.school_tools import (
    get_student_attendance_tool,
    get_child_attendance_tool,
    get_recent_attendance_tool,
    mark_attendance_tool,
    get_school_attendance_analytics_tool,
    create_teacher_support_request_tool,
    create_management_support_request_tool
)

def process_user_chat(
    db: Session, 
    user: User, 
    message: str, 
    language: str = "English"
) -> Dict[str, Any]:
    """
    Executes end-to-end AI reasoning pipeline:
    Guardrails -> Auth check -> Context -> Intent -> Entities -> Authorization -> Tool -> LLM Persona -> Memory -> Trace Log
    """
    pipeline_trace = []
    
    # Step 1: Input Validation & Security Guardrails
    pipeline_trace.append({"step": "Input Validation & Guardrails", "details": f"Analyzing query '{message}' against security rules...", "status": "SUCCESS"})
    is_safe, threat_cat, refusal_msg = evaluate_guardrails(message)
    
    if not is_safe:
        pipeline_trace.append({"step": "Security Guardrail Triggered", "details": f"Threat Category: {threat_cat}. Refusal returned.", "status": "BLOCKED"})
        return {
            "response": refusal_msg,
            "intent": "SECURITY_BLOCK",
            "entities": {"threat_category": threat_cat},
            "persona_applied": user.role,
            "authorization": {"is_allowed": False, "reason": f"Blocked by guardrail: {threat_cat}"},
            "tool_executed": None,
            "tool_result": None,
            "pipeline_trace": pipeline_trace
        }

    # Step 2: Context Retrieval
    pipeline_trace.append({"step": "Context Retrieval", "details": f"Retrieving turn history for user {user.custom_id} ({user.role})", "status": "SUCCESS"})
    memory_context = ConversationMemoryManager.get_last_context(db, user.custom_id)

    # Step 3: Intent Classification
    intent, confidence = classify_intent(message, user.role, memory_context)
    pipeline_trace.append({"step": "Intent Classification", "details": f"Detected Intent: '{intent}' (Confidence: {confidence:.2f})", "status": "SUCCESS"})

    # Step 4: Entity Extraction
    entities = extract_entities(message, memory_context)
    pipeline_trace.append({"step": "Entity Extraction", "details": f"Extracted entities: {entities}", "status": "SUCCESS"})

    # Step 5: Persona Configuration
    persona = get_persona_config(user.role)
    pipeline_trace.append({"step": "Persona Engine", "details": f"Applied Persona: '{persona['title']}' for role '{user.role}'", "status": "SUCCESS"})

    # Step 6: Tool Selection & Authorization & Execution
    tool_executed = None
    tool_result = None
    auth_info = {"is_allowed": True, "reason": "No tool invocation required"}
    escalation_offered = False
    escalation_type = None

    if intent == "GET_OWN_ATTENDANCE":
        tool_executed = "get_student_attendance"
        pipeline_trace.append({"step": "Tool Selection & Authorization", "details": f"Selected tool '{tool_executed}'. Evaluating permissions...", "status": "SUCCESS"})
        tool_result = get_student_attendance_tool(db, user, entities.get("student_id"))
        auth_info = {"is_allowed": tool_result.get("success", False), "reason": tool_result.get("authorized_reason") or tool_result.get("error")}

    elif intent in ["GET_CHILD_ATTENDANCE"]:
        tool_executed = "get_child_attendance"
        pipeline_trace.append({"step": "Tool Selection & Authorization", "details": f"Selected tool '{tool_executed}'. Evaluating permissions...", "status": "SUCCESS"})
        tool_result = get_child_attendance_tool(db, user, user.parent_ref_id, entities.get("student_id"))
        auth_info = {"is_allowed": tool_result.get("success", False), "reason": tool_result.get("authorized_reason") or tool_result.get("error")}
        if user.role == "parent":
            escalation_offered = True
            escalation_type = "TEACHER_CALL"

    elif intent == "GET_RECENT_ATTENDANCE" or (intent == "FOLLOW_UP" and memory_context.get("last_intent") in ["GET_CHILD_ATTENDANCE", "GET_OWN_ATTENDANCE"]):
        tool_executed = "get_recent_attendance"
        pipeline_trace.append({"step": "Tool Selection & Authorization", "details": f"Selected tool '{tool_executed}'. Evaluating permissions...", "status": "SUCCESS"})
        tool_result = get_recent_attendance_tool(db, user, entities.get("student_id"), entities.get("timeframe", "recent"))
        auth_info = {"is_allowed": tool_result.get("success", False), "reason": tool_result.get("authorized_reason") or tool_result.get("error")}

    elif intent == "MARK_ATTENDANCE":
        tool_executed = "mark_attendance"
        pipeline_trace.append({"step": "Tool Selection & Authorization", "details": f"Selected tool '{tool_executed}'. Evaluating teacher class authorization...", "status": "SUCCESS"})
        target_stu = entities.get("student") or entities.get("student_id") or "STU001"
        status_val = entities.get("status", "absent")
        date_val = entities.get("date", "today")
        tool_result = mark_attendance_tool(db, user, target_stu, status_val, date_val)
        auth_info = {"is_allowed": tool_result.get("success", False), "reason": tool_result.get("authorized_reason") or tool_result.get("error")}

    elif intent == "GET_SCHOOL_ATTENDANCE_ANALYTICS":
        tool_executed = "get_school_attendance_analytics"
        pipeline_trace.append({"step": "Tool Selection & Authorization", "details": f"Selected tool '{tool_executed}'. Evaluating management access...", "status": "SUCCESS"})
        tool_result = get_school_attendance_analytics_tool(db, user)
        auth_info = {"is_allowed": tool_result.get("success", False), "reason": tool_result.get("authorized_reason") or tool_result.get("error")}

    elif intent == "REQUEST_TEACHER_SUPPORT":
        tool_executed = "create_teacher_support_request"
        pipeline_trace.append({"step": "Tool Selection & Authorization", "details": f"Selected tool '{tool_executed}'. Submitting request...", "status": "SUCCESS"})
        tool_result = create_teacher_support_request_tool(db, user, "Teacher Escalation Request", message, entities.get("student_id"))
        auth_info = {"is_allowed": True, "reason": "Support request authorized."}

    elif intent == "REQUEST_MANAGEMENT_SUPPORT":
        tool_executed = "create_management_support_request"
        pipeline_trace.append({"step": "Tool Selection & Authorization", "details": f"Selected tool '{tool_executed}'. Submitting request...", "status": "SUCCESS"})
        tool_result = create_management_support_request_tool(db, user, "Management Escalation Request", message)
        auth_info = {"is_allowed": True, "reason": "Support request authorized."}

    # Step 7: LLM Response Generation with Persona & Language
    pipeline_trace.append({"step": "LLM Response Generation", "details": f"Synthesizing natural response in language '{language}'", "status": "SUCCESS"})
    final_response = generate_natural_response(intent, tool_result, persona, language, message)

    # Step 8: Update Conversation Memory
    ConversationMemoryManager.add_turn(db, user.custom_id, message, final_response, intent, entities)
    pipeline_trace.append({"step": "Memory Update", "details": "Persisted dialogue state in session storage", "status": "SUCCESS"})

    return {
        "response": final_response,
        "intent": intent,
        "entities": entities,
        "persona_applied": persona["title"],
        "authorization": auth_info,
        "tool_executed": tool_executed,
        "tool_result": tool_result,
        "escalation_offered": escalation_offered,
        "escalation_type": escalation_type,
        "pipeline_trace": pipeline_trace
    }
