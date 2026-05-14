from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.feedback import Feedback
from app.schemas.feedback import FeedbackRequest, FeedbackOut

router = APIRouter(prefix="/feedback", tags=["Feedback & Ratings"])


@router.post("/", response_model=FeedbackOut)
def submit_feedback(
    body: FeedbackRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if body.target_id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot rate yourself")
    existing = db.query(Feedback).filter(
        Feedback.user_id == current_user.id,
        Feedback.target_id == body.target_id,
    ).first()
    if existing:
        existing.rating = body.rating
        existing.comment = body.comment
        db.commit()
        db.refresh(existing)
        fb = existing
    else:
        fb = Feedback(
            user_id=current_user.id,
            target_id=body.target_id,
            rating=body.rating,
            comment=body.comment,
        )
        db.add(fb)
        db.commit()
        db.refresh(fb)
    return FeedbackOut(
        id=fb.id, user_id=fb.user_id, target_id=fb.target_id,
        rating=fb.rating, comment=fb.comment,
        reviewer_name=current_user.name,
        reviewer_photo=current_user.profile_photo_url,
        created_at=fb.created_at,
    )


@router.get("/{user_id}", response_model=List[FeedbackOut])
def get_user_feedback(
    user_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    rows = (
        db.query(Feedback, User)
        .join(User, User.id == Feedback.user_id)
        .filter(Feedback.target_id == user_id)
        .order_by(Feedback.created_at.desc())
        .all()
    )
    return [
        FeedbackOut(
            id=fb.id, user_id=fb.user_id, target_id=fb.target_id,
            rating=fb.rating, comment=fb.comment,
            reviewer_name=reviewer.name,
            reviewer_photo=reviewer.profile_photo_url,
            created_at=fb.created_at,
        )
        for fb, reviewer in rows
    ]


@router.get("/summary/{user_id}")
def get_feedback_summary(user_id: int, db: Session = Depends(get_db), _=Depends(get_current_user)):
    avg = db.query(func.avg(Feedback.rating)).filter(Feedback.target_id == user_id).scalar()
    count = db.query(func.count(Feedback.id)).filter(Feedback.target_id == user_id).scalar()
    return {
        "user_id": user_id,
        "average_rating": round(float(avg), 1) if avg else None,
        "total_reviews": count or 0,
    }
