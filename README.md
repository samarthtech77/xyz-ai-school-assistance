# XYZ AI — Human-Like AI School Assistant

XYZ AI is a production-quality, original, human-like digital school assistant MVP designed for students, parents, teachers, and school management (principals). It provides natural-language conversation, role-based persona adaptation, 11 Indian language support, Web Speech voice input/TTS, interactive visual AI avatar, backend authorization engine (`authorize(user, action, resource)`), security guardrails against prompt injection and fake role claims, mock school APIs, human escalation support ticketing, and a live developer observability log drawer.

---

## Demo Video Link

- **Live Demo / Video-Walkthrough**: (https://videotourl.com/videos/1787164354608-64bc680c-501d-43eb-97f6-3ddd88b528d8.mp4)

---

## 1. Assessment Requirement → Implementation Mapping

| Assessment Requirement | Implementation Detail in XYZ AI Codebase | Verification Method |
|---|---|---|
| **Human-Like School Assistant** | Multi-role AI reasoning pipeline with persona adaptation, natural dialogue state memory, and empathetic tone | End-to-end chat interface (`app/ai/ai_pipeline.py`) |
| **Role Identification & Authentication** | JWT Bearer Authentication (`app/api/auth.py`). Anonymous fallback removed — protected endpoints strictly require valid JWT and return 401. | `test_missing_and_invalid_jwt_token` |
| **Backend Authorization Engine** | Independent authorization middleware `authorize(user, action, resource)` validating user roles, class rosters, and parent-child relations | `app/security/authorization.py` + Pytest suite |
| **Tool/API Execution** | Backend tool functions (`get_student_attendance`, `mark_attendance`, `get_school_attendance_analytics`) with mandatory internal RBAC | `app/tools/school_tools.py` |
| **Support Ticket Ownership & RBAC** | `GET /api/support/requests` restricted to Principal (403 for others). `TEACHER_CALL` validates parent-child and student-self ownership. | `test_support_ticket_listing_rbac`, `test_ticket_ownership_validation` |
| **Security & Guardrails** | Defense against prompt injection, system prompt extraction, fake role claims ("I am the principal"), and secret leakage | `app/security/guardrails.py` + `tests/test_all.py` |
| **Conversation Memory** | Session-based turn context resolving follow-up queries ("What about last month?", "How was his attendance?") | `app/ai/memory.py` |
| **Persona Engine** | Role-specific prompt configurations (Student: Friendly; Parent: Caring; Teacher: Professional; Principal: Analytical) | `app/ai/personas.py` |
| **Multilingual Support** | Support for 11 Indian languages (English, Hindi, Tamil, Telugu, Marathi, Bengali, Gujarati, Punjabi, Kannada, Malayalam, Urdu) | `test_all_11_languages_chat` |
| **Voice Input & TTS** | Web Speech API Speech-to-Text (STT) + Text-to-Speech (TTS) audio synthesis with language matching and mute controls | `frontend/src/components/VoiceControls.tsx` |
| **AI Avatar Representation** | Interactive React SVG avatar with Idle, Listening, and Speaking animated visual states and audio wave pulses | `frontend/src/components/AIAvatar.tsx` |
| **Human Escalation System** | Real mock support ticket creation (`TEACHER_CALL`, `MANAGEMENT_CALL`) returning backend ticket confirmation IDs | `app/api/support.py` + `EscalationModal.tsx` |
| **Role-Aware Dashboard** | Customized metrics dashboard per role showing student percentage, class roster marking, and overall school analytics | `frontend/src/components/Dashboard.tsx` |
| **Observability & Inspection** | Live developer drawer displaying pipeline trace steps (Guardrails, Intent, Entities, Tool, Security decision) | `frontend/src/components/ObservabilityLog.tsx` |
| **Automated Test Suite** | 20 Pytest test cases validating auth, permissions, attendance queries, teacher marking, ticket RBAC, and all 11 languages | `backend/tests/test_all.py` |

---

## 2. Solution & AI/ML Architecture

```
USER QUERY (Text / Voice)
       ↓
Input Validation & Security Guardrails (app/security/guardrails.py)
       ↓
JWT Session & Role Retrieval (app/api/auth.py)
       ↓
Conversation Memory & Context Resolution (app/ai/memory.py)
       ↓
Intent Classification (app/ai/intent_parser.py)
       ↓
Entity Extraction & Date Normalization (app/ai/entity_extractor.py)
       ↓
Backend Authorization Engine: authorize(user, action, resource)
       ↓
Mock School Tool Execution (app/tools/school_tools.py)
       ↓
LLM Persona Adaptation & Multilingual Synthesis (app/ai/llm_engine.py)
       ↓
Persist Dialogue State + Emit Response + Pipeline Trace
```

### AI/ML Concepts Applied:
1. **Natural Language Understanding (NLU)**: Intent classification across 12 intent categories with entity extraction for student names, dates ("today", "yesterday", "last month"), and statuses ("absent", "present").
2. **Contextual Dialogue Memory**: Maintains multi-turn conversation state to resolve pronouns ("his attendance") and follow-up scopes.
3. **Structured Function & Tool Calling**: Decouples LLM response generation from database access. The LLM requests tools; the backend validates permissions before executing.
4. **Guardrails & Alignment**: Pre-reasoning filters rejecting prompt injection attacks, system prompt extraction, and unauthorized role elevation.

---

## 3. Technology Stack

- **Frontend**: React 18, TypeScript, Vite, Modern Vanilla CSS (Glassmorphism & animations), Lucide Icons, Web Speech API (STT & TTS).
- **Backend**: Python 3.13, FastAPI, SQLAlchemy ORM, SQLite Database, Pytest, Python-Jose (JWT).
- **AI Reasoning**: Dynamic LLM API Engine (supports Google Gemini API via `LLM_API_KEY` and OpenAI API) with high-fidelity built-in multilingual synthesis fallback.

---

## 4. Demo Credentials & Accounts

| Role | Name | Demo ID | Access Rights |
|---|---|---|---|
| **Student** | Aarav Sharma | `STU001` | View own attendance (Class 10-A, 91.2%). Cross-student queries denied. |
| **Parent** | Priya Sharma | `PAR001` | View child Aarav's attendance, submit teacher call request for verified child. |
| **Teacher** | Rahul Verma | `TCH001` | View & mark attendance for Class 10-A students. |
| **Principal** | Anjali Mehta | `ADM001` | Access overall school attendance analytics & list all support requests. |

---

## 5. How to Run the Project Locally

### Prerequisites
- Python 3.10+
- Node.js 18+

### Step 1: Start Backend Server

```bash
# Navigate to backend folder
cd backend

# Install dependencies
python -m pip install -r requirements.txt

# Run FastAPI server
python -m uvicorn app.main:app --reload --port 8000
```
Backend API will be running at: `http://localhost:8000` (API Docs at `http://localhost:8000/docs`).

### Step 2: Start Frontend Development Server

Open a new terminal window:

```bash
# Navigate to frontend folder
cd frontend

# Install dependencies
npm install

# Start Vite dev server
npm run dev
```
Frontend web application will open at: `http://localhost:3000`.

---

## 6. Running Automated Tests

Run the Pytest suite covering all security guardrails, RBAC checks, JWT auth rejections, support ticket ownership, and all 11 languages:

```bash
cd backend
python -m pytest -v tests/test_all.py
```

Expected output: `All test cases passed cleanly`.

---

## 7. License & Author

Developed for the AI Hackathon Competition — **Bharat Academix**.
