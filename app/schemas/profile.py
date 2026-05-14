from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class ProfileOut(BaseModel):
    id: int
    user_id: int
    listing_type: Optional[str] = None
    location: Optional[str] = None
    location_preferences: Optional[List[str]] = []
    budget_min: Optional[int] = 0
    budget_max: Optional[int] = 0
    occupation: Optional[str] = None
    wake_time: Optional[str] = None
    sleep_time: Optional[str] = None
    noise_tolerance: Optional[int] = 50
    cooking_frequency: Optional[str] = None
    cleanliness_level: Optional[int] = 50
    cleaning_schedule: Optional[str] = None
    organization_style: Optional[List[str]] = []
    social_energy: Optional[str] = None
    guest_frequency: Optional[str] = None
    alone_time_importance: Optional[int] = 50
    work_life_balance: Optional[str] = None
    important_values: Optional[List[str]] = []
    conflict_resolution: Optional[str] = None
    pets: Optional[str] = None
    smoking: Optional[str] = None
    drinking: Optional[str] = None
    work_hours: Optional[str] = None
    sleep_schedule: Optional[str] = None
    guest_policy: Optional[str] = None
    food_pref: Optional[str] = None
    vehicle: Optional[str] = None
    personality_tags: Optional[List[str]] = []
    vibes: Optional[List[str]] = []
    bio: Optional[str] = None
    is_active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ── Onboarding step schemas ───────────────────────────────────────────────────

class StepBasicInfo(BaseModel):
    name: str
    age: int
    gender: str
    occupation: Optional[str] = None
    listing_type: Optional[str] = None

class StepLifestyle(BaseModel):
    wake_time: str
    sleep_time: str
    noise_tolerance: int
    cooking_frequency: str

class StepCleanliness(BaseModel):
    cleanliness_level: int
    cleaning_schedule: str
    organization_style: List[str]

class StepSocial(BaseModel):
    social_energy: str
    guest_frequency: str
    alone_time_importance: int

class StepValues(BaseModel):
    work_life_balance: str
    important_values: List[str]
    conflict_resolution: str

class StepPreferences(BaseModel):
    pets: str
    smoking: str
    drinking: str
    budget_min: int
    budget_max: int
    location: str
    location_preferences: List[str]
    food_pref: Optional[str] = None
    bio: Optional[str] = None

class FullProfileUpdate(BaseModel):
    listing_type: Optional[str] = None
    location: Optional[str] = None
    location_preferences: Optional[List[str]] = None
    budget_min: Optional[int] = None
    budget_max: Optional[int] = None
    occupation: Optional[str] = None
    wake_time: Optional[str] = None
    sleep_time: Optional[str] = None
    noise_tolerance: Optional[int] = None
    cooking_frequency: Optional[str] = None
    cleanliness_level: Optional[int] = None
    cleaning_schedule: Optional[str] = None
    organization_style: Optional[List[str]] = None
    social_energy: Optional[str] = None
    guest_frequency: Optional[str] = None
    alone_time_importance: Optional[int] = None
    work_life_balance: Optional[str] = None
    important_values: Optional[List[str]] = None
    conflict_resolution: Optional[str] = None
    pets: Optional[str] = None
    smoking: Optional[str] = None
    drinking: Optional[str] = None
    food_pref: Optional[str] = None
    vehicle: Optional[str] = None
    personality_tags: Optional[List[str]] = None
    vibes: Optional[List[str]] = None
    bio: Optional[str] = None
    work_hours: Optional[str] = None
    sleep_schedule: Optional[str] = None
    guest_policy: Optional[str] = None
