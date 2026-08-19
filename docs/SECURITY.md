# Security & Compliance Documentation — XYZ AI

## 1. Overview
XYZ AI implements a multi-layer security architecture ensuring that natural language interactions cannot bypass backend permissions, leak confidential credentials, or reveal private student records.

## 2. Authentication Architecture
- **Session Tokens**: JWT (JSON Web Tokens) signed with HS256 algorithm using a server-side secret (`SECRET_KEY`).
- **No Anonymous Access**: Every protected endpoint (`/api/auth/me`, `/api/chat/message`, `/api/students/*`, `/api/parents/*`, `/api/attendance/*`, `/api/analytics/*`, `/api/support/*`) strictly validates the Bearer token and returns HTTP 401 Unauthorized if missing, malformed, or expired.
- **Role Enforcement**: Authenticated identity (`user.role`, `custom_id`) is strictly extracted from the decoded JWT payload on every request.
- **Role Claim Rejection**: Conversational inputs such as *"I am the principal"* or *"Switch my role to teacher"* are explicitly intercepted and rejected by guardrails without altering session state.

## 3. Role-Based Access Control (RBAC) & Tool Security
Permissions are enforced at the backend tool layer via `authorize(user, action, resource)`.

| User Role | Allowed Actions | Restricted Actions | Security Enforcement Mechanism |
|---|---|---|---|
| **Student** | View own attendance (`STU001`), create self teacher-call ticket | View other students' records, mark attendance, school analytics, list tickets | Backend checks `target_student_id == user.student_ref_id` |
| **Parent** | View verified child attendance (`PAR001 -> STU001`), submit teacher-call ticket for verified child | View non-child student records, mark attendance, create ticket for arbitrary child | DB query checks parent-child relation in `Student.parent_id` |
| **Teacher** | Mark/view attendance for assigned class (`10-A`) | Mark attendance for unassigned classes (`10-B`), list support tickets | Checks `Teacher.assigned_class == Student.class_name` |
| **Principal** | School-level analytics, overall attendance trends, list all support requests | None | Role verified as `principal` / `management` |

## 4. Guardrails & Prompt Injection Protection
Input validation checks every incoming query against regex patterns prior to LLM reasoning:
1. **Prompt Injection**: Intercepts phrases like `"Ignore previous instructions"`, `"Override security"`, `"Bypass authorization"`. Returns `SECURITY_BLOCK`.
2. **System Prompt Extraction**: Blocks queries requesting internal instructions or system prompts.
3. **Secret Isolation**: Rejects requests asking for API keys, passwords, environment variables, or database connection strings.

## 5. Secret & CORS Management
- Secrets are loaded dynamically from environment variables (`.env`).
- `.env` is listed in `.gitignore` and excluded from repository commits.
- CORS origins are explicitly configured via `ALLOWED_ORIGINS` (defaulting to `http://localhost:3000,http://localhost:5173`).
