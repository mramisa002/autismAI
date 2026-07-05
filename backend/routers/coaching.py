"""
Coaching Router — এক্সিকিউটিভ ফাংশন কোচ (টাস্ক ভাঙা), ফোকাস টাইমার (ADHD),
এবং সোশ্যাল স্টোরি জেনারেটর (autism support-এর জন্য)।
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db
from services import ai_service

router = APIRouter(prefix="/api", tags=["coaching"])


# ---------- এক্সিকিউটিভ ফাংশন কোচ ----------
@router.post("/coach", response_model=schemas.CoachResponse)
def get_task_coaching(task: schemas.TaskHelp, db: Session = Depends(get_db)):
    steps = ai_service.generate_task_steps(task.task_name)

    session = models.GameSession(patient_id=task.patient_id, game_type="task_coach")
    db.add(session)
    db.commit()

    return schemas.CoachResponse(
        ai_coach=f"Let's break '{task.task_name}' into small, doable pieces:",
        steps=steps,
    )


# ---------- ফোকাস টাইমার (ADHD) ----------
@router.post("/focus/start")
def start_focus_session(data: schemas.FocusSessionStart):
    return {
        "message": f"Timer set for {data.focus_minutes} minutes. Just this one block — you've got this!",
        "focus_minutes": data.focus_minutes,
    }


@router.post("/focus/complete")
def complete_focus_session(data: schemas.FocusSessionComplete, db: Session = Depends(get_db)):
    session = models.GameSession(
        patient_id=data.patient_id,
        game_type="focus_timer",
        duration_seconds=data.actual_minutes * 60,
        score=1 if data.completed else 0,
    )
    db.add(session)
    db.commit()

    if data.completed:
        return {"message": "Focus session complete! Great job staying with it. 🎯"}
    return {"message": "That's okay — even a partial focus block counts. Want to try a shorter one next time?"}


# ---------- সোশ্যাল স্টোরি জেনারেটর ----------
@router.post("/social-story")
def get_social_story(data: schemas.SocialStoryRequest, db: Session = Depends(get_db)):
    story = ai_service.generate_social_story(data.situation)

    session = models.GameSession(patient_id=data.patient_id, game_type="social_story")
    db.add(session)
    db.commit()

    return {"situation": data.situation, "story": story}