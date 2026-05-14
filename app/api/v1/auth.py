from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import (
    hash_password, verify_password,
    create_access_token, create_refresh_token, decode_token,
    get_current_user,
)
from app.core.otp_service import generate_otp, save_otp, verify_otp, send_email_otp, send_phone_otp
from app.models.user import User
from app.schemas.auth import (
    RegisterRequest, LoginRequest, SendOTPRequest, VerifyOTPRequest,
    RefreshTokenRequest, ForgotPasswordRequest, ResetPasswordRequest, TokenResponse
)
from app.schemas.user import UserOut

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _issue_tokens(user: User) -> dict:
    data = {"sub": str(user.id)}
    return {
        "access_token": create_access_token(data),
        "refresh_token": create_refresh_token(data),
        "token_type": "bearer",
        "user_id": user.id,
        "is_email_verified": user.is_email_verified,
        "is_phone_verified": user.is_phone_verified,
        "onboarding_step": user.onboarding_step,
    }


@router.post("/register", response_model=TokenResponse)
def register(body: RegisterRequest, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == body.email.lower()).first()
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered. Please log in.")
    if body.phone:
        phone_exists = db.query(User).filter(User.phone == body.phone).first()
        if phone_exists:
            raise HTTPException(status_code=409, detail="Phone number already registered.")

    user = User(
        email=body.email.lower().strip(),
        phone=body.phone,
        password_hash=hash_password(body.password),
        name=body.name,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    otp = generate_otp()
    save_otp(db, user.id, otp, "email", user.email)
    background_tasks.add_task(send_email_otp, user.email, otp, user.name)

    return _issue_tokens(user)


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email.lower()).first()
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account disabled")
    return _issue_tokens(user)


@router.post("/send-otp")
def send_otp(
    body: SendOTPRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    otp = generate_otp()
    if body.otp_type == "email":
        save_otp(db, current_user.id, otp, "email", current_user.email)
        background_tasks.add_task(send_email_otp, current_user.email, otp, current_user.name)
        return {"message": "OTP sent to your email"}
    elif body.otp_type == "phone":
        if not current_user.phone:
            raise HTTPException(status_code=400, detail="No phone number on file")
        save_otp(db, current_user.id, otp, "phone", current_user.phone)
        background_tasks.add_task(send_phone_otp, current_user.phone, otp)
        return {"message": "OTP sent to your phone"}
    raise HTTPException(status_code=400, detail="Invalid OTP type")


@router.post("/verify-otp")
def verify_otp_endpoint(
    body: VerifyOTPRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    success = verify_otp(db, current_user.id, body.otp_code, body.otp_type)
    if not success:
        raise HTTPException(status_code=400, detail="Invalid or expired OTP")

    if body.otp_type == "email":
        current_user.is_email_verified = True
    elif body.otp_type == "phone":
        current_user.is_phone_verified = True
    db.commit()
    return {"message": f"{body.otp_type.capitalize()} verified successfully"}


@router.post("/refresh", response_model=TokenResponse)
def refresh_token(body: RefreshTokenRequest, db: Session = Depends(get_db)):
    payload = decode_token(body.refresh_token)
    if payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    user = db.query(User).filter(User.id == int(payload["sub"])).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return _issue_tokens(user)


@router.post("/forgot-password")
def forgot_password(
    body: ForgotPasswordRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.email == body.email.lower()).first()
    if user:
        otp = generate_otp()
        save_otp(db, user.id, otp, "password_reset", user.email)
        background_tasks.add_task(send_email_otp, user.email, otp, user.name)
    return {"message": "If this email is registered, a reset code has been sent."}


@router.post("/reset-password")
def reset_password(body: ResetPasswordRequest, db: Session = Depends(get_db)):
    from app.models.otp import OTPVerification
    from datetime import datetime, timezone
    record = db.query(OTPVerification).filter(
        OTPVerification.otp_code == body.otp_code,
        OTPVerification.otp_type == "password_reset",
        OTPVerification.is_used == False,
    ).first()
    if not record:
        raise HTTPException(status_code=400, detail="Invalid or expired reset code")
    if datetime.now(timezone.utc) > record.expires_at.replace(tzinfo=timezone.utc):
        raise HTTPException(status_code=400, detail="Reset code expired")
    user = db.query(User).filter(User.id == record.user_id).first()
    user.password_hash = hash_password(body.new_password)
    record.is_used = True
    db.commit()
    return {"message": "Password reset successfully. Please log in."}


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user
