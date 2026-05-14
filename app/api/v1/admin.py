from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from app.core.database import get_db
from app.core.security import get_current_admin
from app.models.user import User
from app.models.profile import Profile
from app.models.message import Message
from app.schemas.user import UserOut

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/stats")
def platform_stats(db: Session = Depends(get_db), _=Depends(get_current_admin)):
    total_users = db.query(func.count(User.id)).filter(User.is_admin == False).scalar()
    verified_users = db.query(func.count(User.id)).filter(
        User.is_admin == False, User.is_email_verified == True
    ).scalar()
    complete_profiles = db.query(func.count(User.id)).filter(
        User.is_admin == False, User.is_profile_complete == True
    ).scalar()
    premium_users = db.query(func.count(User.id)).filter(
        User.is_admin == False, User.plan == "premium"
    ).scalar()
    total_messages = db.query(func.count(Message.id)).scalar()
    return {
        "total_users": total_users,
        "verified_users": verified_users,
        "complete_profiles": complete_profiles,
        "premium_users": premium_users,
        "total_messages": total_messages,
    }


@router.get("/users", response_model=List[UserOut])
def list_users(
    page: int = 1,
    page_size: int = 50,
    db: Session = Depends(get_db),
    _=Depends(get_current_admin),
):
    users = (
        db.query(User)
        .filter(User.is_admin == False)
        .order_by(User.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return users


@router.put("/users/{user_id}/upgrade")
def upgrade_user(user_id: int, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.plan = "premium"
    user.is_verified_badge = True
    db.commit()
    return {"message": f"User {user_id} upgraded to premium"}


@router.put("/users/{user_id}/verify-badge")
def set_verified_badge(
    user_id: int, verified: bool = True,
    db: Session = Depends(get_db), _=Depends(get_current_admin),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_verified_badge = verified
    db.commit()
    return {"message": f"Verified badge {'set' if verified else 'removed'}"}


@router.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_active = False
    db.commit()
    return {"message": f"User {user_id} deactivated"}


@router.put("/users/{user_id}/reset-messages")
def reset_message_count(user_id: int, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.messages_sent = 0
    db.commit()
    return {"message": "Message count reset"}
