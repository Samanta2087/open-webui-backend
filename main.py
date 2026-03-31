"""
Aura Chat - Python Backend
FastAPI server for Flutter AI Chat Application
"""
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import HOST, PORT, CORS_ALLOW_ORIGINS
from database import init_db
from routers import auth, chats, chat, models, users

app = FastAPI(
    title="Aura Chat API",
    description="Backend API for Aura Chat Flutter Application",
    version="1.0.0",
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ALLOW_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Routers
app.include_router(auth.router, prefix="/api/v1/auths", tags=["Authentication"])
app.include_router(users.router, prefix="/api/v1/users", tags=["Users"])
app.include_router(chats.router, prefix="/api/v1/chats", tags=["Chats"])
app.include_router(chat.router, prefix="/api/v1/chat", tags=["Chat Completions"])
app.include_router(models.router, prefix="/api/v1/models", tags=["Models"])


@app.on_event("startup")
def on_startup():
    """Initialize database tables on startup."""
    init_db()
    print("✅ Database initialized")
    print(f"🚀 Server starting on {HOST}:{PORT}")


@app.get("/api/v1/health")
async def health_check():
    return {"status": "ok", "version": "1.0.0"}


@app.get("/")
async def root():
    return {
        "message": "Aura Chat API",
        "docs": "/docs",
        "health": "/api/v1/health",
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=HOST,
        port=PORT,
        reload=True,
        log_level="info",
    )
