from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import datetime


class FeedbackRequest(BaseModel):
    target_id: int
    rating: int
    comment: Optional[str] = None

    @field_validator("rating")
    @classmethod
    def rating_range(cls, v):
        if not 1 <= v <= 5:
            raise ValueError("Rating must be between 1 and 5")
        return v


class FeedbackOut(BaseModel):
    id: int
    user_id: int
    target_id: int
    rating: int
    comment: Optional[str] = None
    reviewer_name: Optional[str] = None
    reviewer_photo: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
