from pydantic import BaseModel
from typing import Optional, List
from .profile import ProfileOut
from .user import UserPublic


class MatchCard(BaseModel):
    user: UserPublic
    profile: Optional[ProfileOut] = None
    compatibility_score: int = 0
    ai_blurb: Optional[str] = None

    class Config:
        from_attributes = True


class BrowseFilters(BaseModel):
    location: Optional[str] = None
    budget_min: Optional[int] = None
    budget_max: Optional[int] = None
    gender: Optional[str] = None
    listing_type: Optional[str] = None
    smoking: Optional[str] = None
    pets: Optional[str] = None
    min_compatibility: Optional[int] = None
    page: int = 1
    page_size: int = 20


class InteractionRequest(BaseModel):
    target_user_id: int
    interaction_type: str  # 'like' | 'skip' | 'block'
