from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    phone = Column(String(20), unique=True, nullable=True)
    password_hash = Column(String(255), nullable=False)

    name = Column(String(100), nullable=True)
    age = Column(Integer, nullable=True)
    gender = Column(String(20), nullable=True)
    profile_photo_url = Column(String(500), nullable=True)

    is_email_verified = Column(Boolean, default=False)
    is_phone_verified = Column(Boolean, default=False)
    is_profile_complete = Column(Boolean, default=False)
    onboarding_step = Column(Integer, default=0)

    plan = Column(String(20), default="free")
    is_verified_badge = Column(Boolean, default=False)
    is_admin = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)

    messages_sent = Column(Integer, default=0)
    fcm_token = Column(String(500), nullable=True)

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc),
                        onupdate=lambda: datetime.now(timezone.utc))

    profile = relationship("Profile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    sent_messages = relationship("Message", foreign_keys="Message.sender_id", back_populates="sender")
    received_messages = relationship("Message", foreign_keys="Message.receiver_id", back_populates="receiver")
    otps = relationship("OTPVerification", back_populates="user", cascade="all, delete-orphan")
    given_feedback = relationship("Feedback", foreign_keys="Feedback.user_id", back_populates="reviewer")
    received_feedback = relationship("Feedback", foreign_keys="Feedback.target_id", back_populates="target")

    @property
    def is_premium(self) -> bool:
        return self.plan == "premium"

    @property
    def can_send_message(self) -> bool:
        from app.core.config import settings
        return self.is_premium or self.messages_sent < settings.FREE_MESSAGE_LIMIT
