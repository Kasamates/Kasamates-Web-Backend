"""
Standalone DB init + seed script.
Run once before starting the server: python init_db.py
"""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

from app.core.database import engine, Base, SessionLocal, create_tables
from app.core.security import hash_password
from app.core.config import settings
from app.models import User, Profile


def seed():
    db = SessionLocal()
    try:
        if not db.query(User).filter(User.email == settings.ADMIN_EMAIL).first():
            admin = User(
                email=settings.ADMIN_EMAIL,
                password_hash=hash_password(settings.ADMIN_PASSWORD),
                name="Admin",
                is_admin=True,
                is_email_verified=True,
                is_phone_verified=True,
                is_profile_complete=True,
                plan="premium",
                is_verified_badge=True,
                onboarding_step=6,
            )
            db.add(admin)
            db.commit()
            print(f"[OK] Admin seeded: {settings.ADMIN_EMAIL} / {settings.ADMIN_PASSWORD}")
        else:
            print("[OK] Admin already exists")

        demo_users = [
            {
                "email": "priya@demo.com", "name": "Priya Sharma", "age": 26, "gender": "Female",
                "password": "demo1234", "occupation": "Software Engineer",
                "location": "Gurgaon Cyber City", "budget_min": 12000, "budget_max": 20000,
                "wake_time": "early_bird", "sleep_time": "night_owl",
                "cleanliness_level": 80, "smoking": "No", "drinking": "Occasionally",
                "social_energy": "ambivert", "food_pref": "Vegetarian",
                "vibes": ["cozy", "bookworm", "fitness"], "bio": "SWE at a startup, love hiking on weekends.",
            },
            {
                "email": "arjun@demo.com", "name": "Arjun Mehra", "age": 28, "gender": "Male",
                "password": "demo1234", "occupation": "Product Manager",
                "location": "Noida Sector 62", "budget_min": 10000, "budget_max": 18000,
                "wake_time": "morning", "sleep_time": "late_night",
                "cleanliness_level": 60, "smoking": "No", "drinking": "No",
                "social_energy": "introvert", "food_pref": "No Preference",
                "vibes": ["chill", "gamer", "quiet"], "bio": "PM by day, gamer by night.",
            },
            {
                "email": "ananya@demo.com", "name": "Ananya Roy", "age": 24, "gender": "Female",
                "password": "demo1234", "occupation": "Marketing Analyst",
                "location": "Hauz Khas", "budget_min": 8000, "budget_max": 15000,
                "wake_time": "morning", "sleep_time": "early",
                "cleanliness_level": 90, "smoking": "No", "drinking": "Socially",
                "social_energy": "extrovert", "food_pref": "Vegan",
                "vibes": ["social", "yoga", "travel"], "bio": "Love hosting dinners and exploring Delhi cafes.",
            },
        ]

        for d in demo_users:
            if not db.query(User).filter(User.email == d["email"]).first():
                u = User(
                    email=d["email"],
                    password_hash=hash_password(d["password"]),
                    name=d["name"], age=d["age"], gender=d["gender"],
                    is_email_verified=True, is_phone_verified=True,
                    is_profile_complete=True, onboarding_step=6,
                )
                db.add(u)
                db.flush()
                p = Profile(
                    user_id=u.id,
                    occupation=d["occupation"],
                    listing_type="seeking",
                    location=d["location"],
                    budget_min=d["budget_min"],
                    budget_max=d["budget_max"],
                    wake_time=d["wake_time"],
                    sleep_time=d["sleep_time"],
                    sleep_schedule=d["sleep_time"],
                    cleanliness_level=d["cleanliness_level"],
                    smoking=d["smoking"],
                    drinking=d["drinking"],
                    social_energy=d["social_energy"],
                    food_pref=d["food_pref"],
                    vibes=d["vibes"],
                    bio=d["bio"],
                    noise_tolerance=50,
                    alone_time_importance=50,
                )
                db.add(p)
                db.commit()
                print(f"[OK] Demo user: {d['name']} ({d['email']})")
    finally:
        db.close()


if __name__ == "__main__":
    print("Initialising Kasamates database...")
    create_tables()
    print("[OK] Tables created")
    seed()
    print("\nDone! Start the server with: python run.py")
    print(f"API docs:  http://localhost:8000/docs")
    print(f"Admin:     {settings.ADMIN_EMAIL} / {settings.ADMIN_PASSWORD}")
