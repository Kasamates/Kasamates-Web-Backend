"""
OTP generation, storage, and delivery.
Email via SMTP, Phone via Fast2SMS (or console log in dev).
"""
import random
import string
import smtplib
import logging
from datetime import datetime, timedelta, timezone
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from sqlalchemy.orm import Session
from .config import settings

logger = logging.getLogger(__name__)


def generate_otp(length: int = 6) -> str:
    return "".join(random.choices(string.digits, k=length))


def save_otp(db: Session, user_id: int, otp_code: str, otp_type: str, contact: str):
    from app.models.otp import OTPVerification
    db.query(OTPVerification).filter(
        OTPVerification.user_id == user_id,
        OTPVerification.otp_type == otp_type,
        OTPVerification.is_used == False,
    ).delete()
    otp = OTPVerification(
        user_id=user_id,
        otp_code=otp_code,
        otp_type=otp_type,
        contact=contact,
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=settings.OTP_EXPIRE_MINUTES),
    )
    db.add(otp)
    db.commit()


def verify_otp(db: Session, user_id: int, otp_code: str, otp_type: str) -> bool:
    from app.models.otp import OTPVerification
    record = db.query(OTPVerification).filter(
        OTPVerification.user_id == user_id,
        OTPVerification.otp_code == otp_code,
        OTPVerification.otp_type == otp_type,
        OTPVerification.is_used == False,
    ).first()
    if not record:
        return False
    if datetime.now(timezone.utc) > record.expires_at.replace(tzinfo=timezone.utc):
        return False
    record.is_used = True
    db.commit()
    return True


def send_email_otp(email: str, otp_code: str, name: str = ""):
    subject = "Your Kasamates Verification Code"
    body = f"""
    <html><body style="font-family:DM Sans,sans-serif;background:#DCC4AF;padding:40px;">
    <div style="max-width:480px;margin:auto;background:#FEFCF9;border-radius:16px;padding:40px;">
      <h2 style="color:#5A1F1B;margin-bottom:8px;">Verify your email</h2>
      <p style="color:#5A1F1B;margin-bottom:24px;">Hi {name or 'there'}, use this code to verify your Kasamates account.</p>
      <div style="background:#DCC4AF;border-radius:12px;padding:24px;text-align:center;margin-bottom:24px;">
        <span style="font-size:36px;font-weight:700;letter-spacing:12px;color:#5A1F1B;">{otp_code}</span>
      </div>
      <p style="color:#B25A5A;font-size:14px;">This code expires in {settings.OTP_EXPIRE_MINUTES} minutes. Do not share it with anyone.</p>
      <hr style="border:none;border-top:1px solid #DCC4AF;margin:24px 0;">
      <p style="color:#6F7740;font-size:12px;">Kasamates · homemates, perfectly matched.</p>
    </div></body></html>
    """
    if not settings.SMTP_USER or not settings.SMTP_PASSWORD:
        logger.info(f"[DEV EMAIL OTP] {email} → {otp_code}")
        return True
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = settings.EMAIL_FROM
        msg["To"] = email
        msg.attach(MIMEText(body, "html"))
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.sendmail(settings.SMTP_USER, [email], msg.as_string())
        return True
    except Exception as exc:
        logger.error(f"Email OTP send failed: {exc}")
        logger.info(f"[FALLBACK EMAIL OTP] {email} → {otp_code}")
        return False


def send_phone_otp(phone: str, otp_code: str):
    if not settings.FAST2SMS_API_KEY:
        logger.info(f"[DEV PHONE OTP] {phone} → {otp_code}")
        return True
    try:
        import httpx
        response = httpx.post(
            "https://www.fast2sms.com/dev/bulkV2",
            headers={"authorization": settings.FAST2SMS_API_KEY},
            json={
                "route": "otp",
                "variables_values": otp_code,
                "numbers": phone.lstrip("+91").lstrip("+"),
            },
            timeout=10,
        )
        data = response.json()
        if data.get("return"):
            return True
        logger.warning(f"Fast2SMS response: {data}")
        return False
    except Exception as exc:
        logger.error(f"Phone OTP send failed: {exc}")
        logger.info(f"[FALLBACK PHONE OTP] {phone} → {otp_code}")
        return False
