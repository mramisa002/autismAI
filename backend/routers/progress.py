"""
Progress Router — XP, লেভেল, স্ট্রিক, এবং ব্যাজ ট্র্যাক করে
(মোটিভেশন ধরে রাখার জন্য গেমিফিকেশন লেয়ার — রেফারেন্স আর্কিটেকচারের
GameStore/ProgressStore-এর ব্যাকএন্ড ভার্সন)
"""
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db

router = APIRouter(prefix="/api", tags=["progress"])

XP_PER_ACTIVITY = 10
BADGE_THRESHOLDS = {3: "Getting Started", 7: "Consistent Star", 14: "Superstar Streak"}


def _get_or_create_progress(patient_id: int, db: Session) -> models.Progress:
    progress = db.query(models.Progress).filter_by(patient_id=patient_id).first()
    if not progress:
        progress = models.Progress(patient_id=patient_id, xp=0, level=1, streak_days=0)
        db.add(progress)
        db.commit()
        db.refresh(progress)
    return progress


@router.post("/progress/{patient_id}/award", response_model=schemas.ProgressOut)
def award_xp(patient_id: int, db: Session = Depends(get_db)):
    """যেকোনো একটিভিটি শেষ করলে এখান থেকে XP দেওয়া হয়
    (দিনে প্রথমবার কল হলে স্ট্রিক আপডেট হয়)"""
    progress = _get_or_create_progress(patient_id, db)

    today = datetime.utcnow().date()
    last_active = progress.last_active_date.date() if progress.last_active_date else None

    if last_active != today:
        if last_active == today - timedelta(days=1):
            progress.streak_days += 1
        else:
            progress.streak_days = 1
        progress.last_active_date = datetime.utcnow()

    progress.xp += XP_PER_ACTIVITY
    progress.level = 1 + progress.xp // 100

    earned_badges = {b for b in progress.badges.split(",") if b}
    for threshold, badge in BADGE_THRESHOLDS.items():
        if progress.streak_days >= threshold:
            earned_badges.add(badge)
    progress.badges = ",".join(sorted(earned_badges))

    db.commit()
    db.refresh(progress)

    return schemas.ProgressOut(
        xp=progress.xp,
        level=progress.level,
        streak_days=progress.streak_days,
        badges=[b for b in progress.badges.split(",") if b],
    )


@router.get("/progress/{patient_id}", response_model=schemas.ProgressOut)
def get_progress(patient_id: int, db: Session = Depends(get_db)):
    progress = db.query(models.Progress).filter_by(patient_id=patient_id).first()
    if not progress:
        raise HTTPException(status_code=404, detail="No progress yet — complete an activity first!")
    return schemas.ProgressOut(
        xp=progress.xp,
        level=progress.level,
        streak_days=progress.streak_days,
        badges=[b for b in progress.badges.split(",") if b],
    )