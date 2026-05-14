from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, JSON, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.core.database import Base


class Profile(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)

    listing_type = Column(String(20), nullable=True)  # 'seeking' | 'have_room' | 'both'

    # Location & Budget
    location = Column(String(100), nullable=True)
    location_preferences = Column(JSON, default=list)  # list of preferred areas
    budget_min = Column(Integer, default=0)
    budget_max = Column(Integer, default=0)
    occupation = Column(String(100), nullable=True)

    # Section 1: Lifestyle & Daily Habits
    wake_time = Column(String(50), nullable=True)       # early_bird | morning | afternoon | night_owl
    sleep_time = Column(String(50), nullable=True)
    noise_tolerance = Column(Integer, default=50)        # 0-100 slider
    cooking_frequency = Column(String(50), nullable=True)

    # Section 2: Cleanliness & Organisation
    cleanliness_level = Column(Integer, default=50)     # 0-100 slider
    cleaning_schedule = Column(String(50), nullable=True)
    organization_style = Column(JSON, default=list)     # tags array

    # Section 3: Social Life & Guests
    social_energy = Column(String(20), nullable=True)   # introvert | ambivert | extrovert
    guest_frequency = Column(String(50), nullable=True)
    alone_time_importance = Column(Integer, default=50)  # 0-100 slider

    # Section 4: Values & Lifestyle
    work_life_balance = Column(String(50), nullable=True)
    important_values = Column(JSON, default=list)       # tags array (max 3)
    conflict_resolution = Column(String(50), nullable=True)

    # Section 5: Preferences & Deal-Breakers
    pets = Column(String(50), nullable=True)
    smoking = Column(String(50), nullable=True)
    drinking = Column(String(50), nullable=True)

    # Legacy / additional fields
    work_hours = Column(String(50), nullable=True)
    sleep_schedule = Column(String(50), nullable=True)
    guest_policy = Column(String(50), nullable=True)
    food_pref = Column(String(50), nullable=True)
    vehicle = Column(String(50), nullable=True)
    personality_tags = Column(JSON, default=list)
    vibes = Column(JSON, default=list)

    bio = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc),
                        onupdate=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="profile")
