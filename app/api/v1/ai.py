from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.profile import Profile
from app.services.ai_service import predict_conflict, get_match_blurb, get_roommate_suggestions

router = APIRouter(prefix="/ai", tags=["AI Features"])


def _profile_dict(p: Profile) -> dict:
    if not p:
        return {}
    return {
        "budget_min": p.budget_min, "budget_max": p.budget_max,
        "cleanliness_level": p.cleanliness_level, "cleanliness": p.cleanliness_level,
        "smoking": p.smoking, "drinking": p.drinking,
        "sleep_schedule": p.sleep_schedule, "sleep_time": p.sleep_time,
        "wake_time": p.wake_time, "food_pref": p.food_pref,
        "vibes": p.vibes or [], "personality_tags": p.personality_tags or [],
        "social_energy": p.social_energy, "pets": p.pets,
        "noise_tolerance": p.noise_tolerance,
        "guest_frequency": p.guest_frequency, "guest_policy": p.guest_policy,
        "location": p.location, "occupation": p.occupation, "bio": p.bio,
        "important_values": p.important_values or [],
    }


@router.post("/conflict-predict/{target_user_id}")
def conflict_predict(
    target_user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    target = db.query(User).filter(User.id == target_user_id, User.is_active == True).first()
    if not target:
        raise HTTPException(status_code=404, detail="User not found")
    my_profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    their_profile = db.query(Profile).filter(Profile.user_id == target_user_id).first()
    report = predict_conflict(
        _profile_dict(my_profile), _profile_dict(their_profile),
        current_user.name or "You", target.name or "Them",
    )
    return {"report": report}


@router.post("/match-blurb/{target_user_id}")
def match_blurb(
    target_user_id: int,
    compatibility_score: int = 0,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    target = db.query(User).filter(User.id == target_user_id, User.is_active == True).first()
    if not target:
        raise HTTPException(status_code=404, detail="User not found")
    my_profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    their_profile = db.query(Profile).filter(Profile.user_id == target_user_id).first()
    blurb = get_match_blurb(
        _profile_dict(my_profile), _profile_dict(their_profile),
        target.name or "This person", compatibility_score,
    )
    return {"blurb": blurb}


@router.get("/suggestions")
def roommate_suggestions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    suggestions = get_roommate_suggestions(_profile_dict(profile))
    return {"suggestions": suggestions}
