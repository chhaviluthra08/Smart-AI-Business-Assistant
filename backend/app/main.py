from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
from app.api import auth, documents, chat, admin

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AI Business Assistant API",
    description="Backend API for the AI Business Assistant Platform MVP",
    version="0.1.0"
)

@app.on_event("startup")
def seed_admin_user():
    from app.db.database import SessionLocal
    from app.models.all import User
    from app.core.security import get_password_hash
    
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.email == "admin@example.com").first()
        if not admin:
            admin_user = User(
                email="admin@example.com",
                hashed_password=get_password_hash("admin123"),
                full_name="System Admin",
                role="admin"
            )
            db.add(admin_user)
            db.commit()
            logger.info("Default admin user created: admin@example.com / admin123")
    except Exception as e:
        logger.error(f"Failed to seed admin user: {e}")
    finally:
        db.close()

# CORS configuration
origins = [
    "http://localhost:5173", # Vite default
    "http://127.0.0.1:5173",
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(documents.router, prefix="/api/documents", tags=["documents"])
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])
app.include_router(admin.router, prefix="/api/admin", tags=["admin"])

@app.get("/")
async def root():
    return {"message": "Welcome to the AI Business Assistant API"}

@app.get("/health")
async def health_check():
    return {"status": "ok"}
