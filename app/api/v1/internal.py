"""
Internal API — server-to-server only.
Used exclusively by the Kasamates App Backend to fetch web user profiles for
cross-platform matching. Never called by the React frontend or end users.

Secured by X-Internal-Api-Key header (shared secret, not JWT).
"""
import os
from fastapi import APIRouter, Depends, HTTPException, Header, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import Optional
from app.core.database import get_db
from app.models.user import User
from app.models.profile import Profile

router = APIRouter(prefix="/internal", tags=["Internal (App Backend Bridge)"])

# Read the shared key from environment
_INTERNAL_KEY = os.getenv("WEB_INTERNAL_API_KEY", "kasa-internal-bridge-key-change-this")


def _verify_internal_key(x_internal_api_key: str = Header(...)):
    if x_internal_api_key != _INTERNAL_KEY:
        raise HTTPException(status_code=403, detail="Invalid internal API key")


@router.get("/matching-profiles")
def get_matching_profiles(
    location: Optional[str] = Query(None),
    budget_min: Optional[int] = Query(None),
    budget_max: Optional[int] = Query(None),
    gender: Optional[str] = Query(None),
    listing_type: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
    _: None = Depends(_verify_internal_key),
):
    """
    Returns anonymized web user profiles for cross-platform matching.
    Called by the app backend's web_sync_service — not by any client.
    Only complete, active, non-admin profiles are included.
    Sensitive fields (email, phone, password_hash) are excluded.
    """
    q = (
        db.query(User, Profile)
        .join(Profile, User.id == Profile.user_id)
        .filter(
            User.is_active == True,
            User.is_admin == False,
            User.is_profile_complete == True,
            Profile.is_active == True,
        )
    )

    if location:     q = q.filter(Profile.location.ilike(f"%{location}%"))
    if budget_min:   q = q.filter(Profile.budget_max >= budget_min)
    if budget_max:   q = q.filter(Profile.budget_min <= budget_max)
    if gender:       q = q.filter(User.gender == gender)
    if listing_type: q = q.filter(Profile.listing_type == listing_type)

    rows = q.limit(limit).all()

    profiles = []
    for user, profile in rows:
        profiles.append({
            "web_user_id": user.id,
            "source": "web",
            "name": user.name,
            "age": user.age,
            "gender": user.gender,
            "profile_photo_url": user.profile_photo_url,
            "plan": user.plan,
            "is_verified_badge": user.is_verified_badge,
            # All matching-relevant fields
            "listing_type": profile.listing_type,
            "location": profile.location,
            "location_preferences": profile.location_preferences,
            "budget_min": profile.budget_min,
            "budget_max": profile.budget_max,
            "occupation": profile.occupation,
            "wake_time": profile.wake_time,
            "sleep_time": profile.sleep_time,
            "sleep_schedule": profile.sleep_schedule,
            "noise_tolerance": profile.noise_tolerance,
            "cooking_frequency": profile.cooking_frequency,
            "cleanliness_level": profile.cleanliness_level,
            "cleanliness": profile.cleanliness_level,
            "cleaning_schedule": profile.cleaning_schedule,
            "organization_style": profile.organization_style,
            "social_energy": profile.social_energy,
            "guest_frequency": profile.guest_frequency,
            "alone_time_importance": profile.alone_time_importance,
            "work_life_balance": profile.work_life_balance,
            "important_values": profile.important_values,
            "conflict_resolution": profile.conflict_resolution,
            "pets": profile.pets,
            "smoking": profile.smoking,
            "drinking": profile.drinking,
            "food_pref": profile.food_pref,
            "vehicle": profile.vehicle,
            "personality_tags": profile.personality_tags,
            "vibes": profile.vibes,
            "bio": profile.bio,
        })

    return {"profiles": profiles, "count": len(profiles), "source": "web"}


@router.get("/health")
def internal_health(_: None = Depends(_verify_internal_key)):
    return {"status": "ok", "service": "kasamates-web-backend"}
