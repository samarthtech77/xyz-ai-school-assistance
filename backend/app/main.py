from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from app.config import ALLOWED_ORIGINS
from app.models.database import init_db
from app.seed_data import seed_database
from app.api import auth, attendance, analytics, support, chat

app = FastAPI(
    title="XYZ AI - Human-Like AI School Assistant API",
    description="Backend API powering XYZ AI School Assistant with RBAC, Tool Security, Multi-lingual NLP, and Support Escalation.",
    version="1.0.0"
)

# Configurable CORS origins
origins_list = [o.strip() for o in ALLOWED_ORIGINS.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(auth.router)
app.include_router(attendance.router)
app.include_router(analytics.router)
app.include_router(support.router)
app.include_router(chat.router)

@app.on_event("startup")
def startup_db():
    init_db()
    try:
        seed_database()
    except Exception as e:
        print(f"Seed note: {e}")

@app.get("/")
def health_check():
    return {
        "status": "online",
        "service": "XYZ AI - Human-Like AI School Assistant Backend",
        "version": "1.0.0",
        "roles_supported": ["student", "parent", "teacher", "principal"]
    }

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
