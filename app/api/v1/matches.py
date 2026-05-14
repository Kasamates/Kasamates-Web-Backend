from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, not_
from typing import Optional, List
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.profile import Profile
from app.models.interaction import UserInteraction
from app.services.matching_service import calculate_compatibility, get_compatibility_breakdown
from app.services.ai_service import get_match_blurb

router = APIRouter(prefix="/matches", tags=["Browse & Matching"])


def _profile_to_dict(p: Profile) -> dict:
    if not p:
        return {}
    return {
        "budget_min": p.budget_min,
        "budget_max": p.budget_max,
        "cleanliness_level": p.cleanliness_level,
        "cleanliness": p.cleanliness_level,
        "smoking": p.smoking,
        "drinking": p.drinking,
        "sleep_schedule": p.sleep_schedule,
        "sleep_time": p.sleep_time,
        "wake_time": p.wake_time,
        "food_pref": p.food_pref,
        "vibes": p.vibes or [],
        "personality_tags": p.personality_tags or [],
        "social_energy": p.social_energy,
        "pets": p.pets,
        "noise_tolerance": p.noise_tolerance,
        "guest_frequency": p.guest_frequency,
        "location": p.location,
        "occupation": p.occupation,
        "bio": p.bio,
        "important_values": p.important_values or [],
        "guest_policy": p.guest_policy,
    }


@router.get("/browse")
def browse_profiles(
    location: Optional[str] = Query(None),
    budget_min: Optional[int] = Query(None),
    budget_max: Optional[int] = Query(None),
    gender: Optional[str] = Query(None),
    listing_type: Optional[str] = Query(None),
    smoking: Optional[str] = Query(None),
    pets: Optional[str] = Query(None),
    min_compatibility: Optional[int] = Query(None, ge=0, le=100),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=50),
    ai_blurbs: bool = Query(False, description="Include AI match blurbs (slower)"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    blocked_ids = db.query(UserInteraction.target_id).filter(
        UserInteraction.user_id == current_user.id,
        UserInteraction.interaction_type == "block",
    ).subquery()

    query = (
        db.query(User, Profile)
        .join(Profile, User.id == Profile.user_id)
        .filter(
            User.id != current_user.id,
            User.is_active == True,
            User.is_admin == False,
            User.is_profile_complete == True,
            Profile.is_active == True,
            not_(User.id.in_(blocked_ids)),
        )
    )

    if location:
        query = query.filter(Profile.location.ilike(f"%{location}%"))
    if budget_min:
        query = query.filter(Profile.budget_max >= budget_min)
    if budget_max:
        query = query.filter(Profile.budget_min <= budget_max)
    if gender:
        query = query.filter(User.gender == gender)
    if listing_type:
        query = query.filter(Profile.listing_type == listing_type)
    if smoking:
        query = query.filter(Profile.smoking == smoking)
    if pets:
        query = query.filter(Profile.pets == pets)

    all_results = query.all()

    my_profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    my_dict = _profile_to_dict(my_profile) if my_profile else {}

    cards = []
    for user, profile in all_results:
        p_dict = _profile_to_dict(profile)
        score = calculate_compatibility(my_dict, p_dict)
        if min_compatibility and score < min_compatibility:
            continue
        card = {
            "user": {
                "id": user.id,
                "name": user.name,
                "age": user.age,
                "gender": user.gender,
                "profile_photo_url": user.profile_photo_url,
                "plan": user.plan,
                "is_verified_badge": user.is_verified_badge,
                "created_at": user.created_at.isoformat() if user.created_at else None,
            },
            "profile": p_dict,
            "compatibility_score": score,
            "ai_blurb": None,
        }
        if ai_blurbs and user.name:
            card["ai_blurb"] = get_match_blurb(my_dict, p_dict, user.name, score)
        cards.append(card)

    cards.sort(key=lambda c: c["compatibility_score"], reverse=True)

    start = (page - 1) * page_size
    return {
        "total": len(cards),
        "page": page,
        "page_size": page_size,
        "results": cards[start : start + page_size],
    }


@router.get("/compatibility/{user_id}")
def get_compatibility(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    target = db.query(User).filter(User.id == user_id, User.is_active == True).first()
    if not target:
        raise HTTPException(status_code=404, detail="User not found")

    my_profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    their_profile = db.query(Profile).filter(Profile.user_id == user_id).first()

    my_dict = _profile_to_dict(my_profile) if my_profile else {}
    their_dict = _profile_to_dict(their_profile) if their_profile else {}

    score = calculate_compatibility(my_dict, their_dict)
    breakdown = get_compatibility_breakdown(my_dict, their_dict)
    ai_report = None

    return {
        "user_id": user_id,
        "compatibility_score": score,
        "breakdown": breakdown,
        "ai_report": ai_report,
    }


@router.post("/interaction")
def record_interaction(
    target_user_id: int,
    interaction_type: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if interaction_type not in ("like", "skip", "block"):
        raise HTTPException(status_code=400, detail="Invalid interaction type")
    existing = db.query(UserInteraction).filter(
        UserInteraction.user_id == current_user.id,
        UserInteraction.target_id == target_user_id,
    ).first()
    if existing:
        existing.interaction_type = interaction_type
    else:
        db.add(UserInteraction(
            user_id=current_user.id,
            target_id=target_user_id,
            interaction_type=interaction_type,
        ))
    db.commit()
    return {"message": f"Interaction '{interaction_type}' recorded"}


@router.get("/liked")
def get_liked_profiles(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    liked = (
        db.query(User)
        .join(UserInteraction, User.id == UserInteraction.target_id)
        .filter(
            UserInteraction.user_id == current_user.id,
            UserInteraction.interaction_type == "like",
            User.is_active == True,
        )
        .all()
    )
    return [{"id": u.id, "name": u.name, "photo": u.profile_photo_url} for u in liked]
