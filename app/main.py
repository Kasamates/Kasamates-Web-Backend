import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from app.core.config import settings
from app.core.database import create_tables
from app.api.v1.router import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    _seed_admin()
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    yield


def _seed_admin():
    from app.core.database import SessionLocal
    from app.core.security import hash_password
    from app.models.user import User
    db = SessionLocal()
    try:
        if not db.query(User).filter(User.email == settings.ADMIN_EMAIL).first():
            admin = User(
                email=settings.ADMIN_EMAIL,
                password_hash=hash_password(settings.ADMIN_PASSWORD),
                name="Admin",
                is_admin=True,
                is_email_verified=True,
                is_profile_complete=True,
                plan="premium",
                is_verified_badge=True,
            )
            db.add(admin)
            db.commit()
    finally:
        db.close()


app = FastAPI(
    title="Kasamates API",
    description=(
        "Backend for Kasamates — AI-powered roommate matching platform.\n\n"
        "**Auth flow:** Register → Verify Email OTP → Complete 6-step onboarding → Browse matches.\n\n"
        "All protected endpoints require `Authorization: Bearer <access_token>`."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)

upload_dir = settings.UPLOAD_DIR
os.makedirs(upload_dir, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=upload_dir), name="uploads")


@app.get("/", tags=["Health"])
def root():
    return {
        "app": settings.APP_NAME,
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "environment": settings.APP_ENV,
    }


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}
