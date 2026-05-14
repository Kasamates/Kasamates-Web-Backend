"""
Onboarding flow — 6 steps covering the full personality quiz.
Frontend calls these sequentially after email OTP verification.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.profile import Profile
from app.schemas.profile import (
    ProfileOut, StepBasicInfo, StepLifestyle, StepCleanliness,
    StepSocial, StepValues, StepPreferences
)

router = APIRouter(prefix="/onboarding", tags=["Onboarding"])


def _get_or_create_profile(db: Session, user: User) -> Profile:
    profile = db.query(Profile).filter(Profile.user_id == user.id).first()
    if not profile:
        profile = Profile(user_id=user.id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile


@router.get("/status")
def get_status(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    return {
        "onboarding_step": current_user.onboarding_step,
        "is_email_verified": current_user.is_email_verified,
        "is_phone_verified": current_user.is_phone_verified,
        "is_profile_complete": current_user.is_profile_complete,
        "has_profile": profile is not None,
        "steps_completed": {
            0: False,
            1: current_user.onboarding_step >= 1,
            2: current_user.onboarding_step >= 2,
            3: current_user.onboarding_step >= 3,
            4: current_user.onboarding_step >= 4,
            5: current_user.onboarding_step >= 5,
            6: current_user.onboarding_step >= 6,
        }
    }


@router.post("/step/1-basic-info")
def step_basic_info(
    body: StepBasicInfo,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    current_user.name = body.name
    current_user.age = body.age
    current_user.gender = body.gender
    profile = _get_or_create_profile(db, current_user)
    profile.occupation = body.occupation
    profile.listing_type = body.listing_type
    if current_user.onboarding_step < 1:
        current_user.onboarding_step = 1
    db.commit()
    return {"message": "Step 1 saved", "next_step": 2}


@router.post("/step/2-lifestyle")
def step_lifestyle(
    body: StepLifestyle,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.onboarding_step < 1:
        raise HTTPException(status_code=400, detail="Complete step 1 first")
    profile = _get_or_create_profile(db, current_user)
    profile.wake_time = body.wake_time
    profile.sleep_time = body.sleep_time
    profile.noise_tolerance = body.noise_tolerance
    profile.cooking_frequency = body.cooking_frequency
    profile.sleep_schedule = body.sleep_time
    if current_user.onboarding_step < 2:
        current_user.onboarding_step = 2
    db.commit()
    return {"message": "Step 2 saved", "next_step": 3}


@router.post("/step/3-cleanliness")
def step_cleanliness(
    body: StepCleanliness,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.onboarding_step < 2:
        raise HTTPException(status_code=400, detail="Complete step 2 first")
    profile = _get_or_create_profile(db, current_user)
    profile.cleanliness_level = body.cleanliness_level
    profile.cleaning_schedule = body.cleaning_schedule
    profile.organization_style = body.organization_style
    if current_user.onboarding_step < 3:
        current_user.onboarding_step = 3
    db.commit()
    return {"message": "Step 3 saved", "next_step": 4}


@router.post("/step/4-social")
def step_social(
    body: StepSocial,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.onboarding_step < 3:
        raise HTTPException(status_code=400, detail="Complete step 3 first")
    profile = _get_or_create_profile(db, current_user)
    profile.social_energy = body.social_energy
    profile.guest_frequency = body.guest_frequency
    profile.alone_time_importance = body.alone_time_importance
    profile.guest_policy = body.guest_frequency
    if current_user.onboarding_step < 4:
        current_user.onboarding_step = 4
    db.commit()
    return {"message": "Step 4 saved", "next_step": 5}


@router.post("/step/5-values")
def step_values(
    body: StepValues,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.onboarding_step < 4:
        raise HTTPException(status_code=400, detail="Complete step 4 first")
    profile = _get_or_create_profile(db, current_user)
    profile.work_life_balance = body.work_life_balance
    profile.important_values = body.important_values
    profile.conflict_resolution = body.conflict_resolution
    if current_user.onboarding_step < 5:
        current_user.onboarding_step = 5
    db.commit()
    return {"message": "Step 5 saved", "next_step": 6}


@router.post("/step/6-preferences")
def step_preferences(
    body: StepPreferences,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.onboarding_step < 5:
        raise HTTPException(status_code=400, detail="Complete step 5 first")
    profile = _get_or_create_profile(db, current_user)
    profile.pets = body.pets
    profile.smoking = body.smoking
    profile.drinking = body.drinking
    profile.budget_min = body.budget_min
    profile.budget_max = body.budget_max
    profile.location = body.location
    profile.location_preferences = body.location_preferences
    profile.food_pref = body.food_pref
    profile.bio = body.bio
    current_user.onboarding_step = 6
    current_user.is_profile_complete = True
    db.commit()
    return {"message": "Profile complete! Welcome to Kasamates.", "next_step": None}


@router.get("/profile", response_model=ProfileOut)
def get_my_onboarding_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile
