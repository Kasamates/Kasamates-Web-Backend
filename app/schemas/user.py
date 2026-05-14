from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class UserOut(BaseModel):
    id: int
    email: str
    phone: Optional[str] = None
    name: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    profile_photo_url: Optional[str] = None
    is_email_verified: bool
    is_phone_verified: bool
    is_profile_complete: bool
    onboarding_step: int
    plan: str
    is_verified_badge: bool
    is_admin: bool
    messages_sent: int
    created_at: datetime

    class Config:
        from_attributes = True


class UserPublic(BaseModel):
    id: int
    name: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    profile_photo_url: Optional[str] = None
    plan: str
    is_verified_badge: bool
    created_at: datetime

    class Config:
        from_attributes = True


class UpdateUserRequest(BaseModel):
    name: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    phone: Optional[str] = None
    fcm_token: Optional[str] = None
