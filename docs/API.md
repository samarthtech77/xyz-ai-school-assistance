# API Documentation — XYZ AI Backend Services

Base URL: `http://localhost:8000/api`

---

## 1. Authentication Endpoints

### `POST /api/auth/login`
- **Purpose**: Authenticate demo user and issue JWT bearer session.
- **Request Body**:
  ```json
  { "custom_id": "STU001" }
  ```
- **Response**:
  ```json
  {
    "access_token": "eyJhbGci...",
    "token_type": "bearer",
    "user": {
      "user_id": "1",
      "username": "aarav",
      "full_name": "Aarav Sharma",
      "role": "student",
      "custom_id": "STU001",
      "student_id": "STU001"
    }
  }
  ```

### `GET /api/auth/me`
- **Purpose**: Retrieve current authenticated identity.
- **Headers**: `Authorization: Bearer <token>`
- **Error Response**: `401 Unauthorized` if Bearer token is missing or invalid.

### `GET /api/auth/demo-accounts`
- **Purpose**: Retrieve pre-seeded demo accounts for quick role-switching UI.

---

## 2. AI Chat & Memory Endpoints

### `POST /api/chat/message`
- **Purpose**: Main conversational AI reasoning pipeline.
- **Headers**: `Authorization: Bearer <token>`
- **Request Body**:
  ```json
  {
    "message": "How much attendance does my child have?",
    "language": "English"
  }
  ```

---

## 3. Support Escalation Endpoints

### `POST /api/support/teacher`
- **Purpose**: Create a teacher support call request.
- **Headers**: `Authorization: Bearer <token>`
- **Validation**:
  - Parents can only create requests for their verified child (`403` otherwise).
  - Students can only create requests for themselves (`403` otherwise).

### `POST /api/support/management`
- **Purpose**: Create a management support request.

### `GET /api/support/requests`
- **Purpose**: List all support requests in the school system.
- **Access Control**: Restricted to `principal` role ONLY. Non-principal users receive `403 Forbidden`.
