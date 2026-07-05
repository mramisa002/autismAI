"""
Wellbeing Router — দৈনিক চেক-ইন (সেফটি অ্যালার্ট সহ), উৎসাহ বার্তা,
এবং ইমোশন রিকগনিশন গেম (মুখের অভিব্যক্তি চিনতে শেখা, autism support-এর
জন্য একটা প্রমাণিত পদ্ধতি — মূল রেফারেন্স আর্কিটেকচারের CV/pose game-এর
জায়গায় এটা বসানো হলো)।
"""
import random

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db
from services import ai_service

router = APIRouter(prefix="/api", tags=["wellbeing"])


# ---------- দরজা ১: দৈনিক চেক-ইন (Safety Check) ----------
@router.post("/checkin", response_model=schemas.CheckInResponse)
def submit_daily_checkin(data: schemas.DailyCheckIn, db: Session = Depends(get_db)):
    alert = data.anxiety_level > 7 or data.sensory_overload

    checkin = models.CheckIn(
        patient_id=data.patient_id,
        mood=data.mood,
        anxiety_level=data.anxiety_level,
        sensory_overload=data.sensory_overload,
        alert_triggered=alert,
    )
    db.add(checkin)
    db.commit()

    if alert:
        return schemas.CheckInResponse(
            status="alert",
            message=(
                "It seems like you might need a calm moment right now. "
                "Let's breathe together: 4 seconds in, 4 seconds hold, 6 seconds out."
            ),
            recommended_action="play_breathing_game",
        )

    return schemas.CheckInResponse(
        status="success",
        message="Thanks for checking in! Let's see what's on today's dashboard.",
        recommended_action="show_dashboard",
    )


# ---------- দরজা ২: উৎসাহ দেওয়া ----------
@router.get("/encouragement")
def get_positive_vibes():
    return {"message": ai_service.generate_encouragement()}


# ---------- দরজা ৩: ইমোশন রিকগনিশন গেম ----------
EMOTION_QUESTIONS = [
    {"id": "e1", "emoji": "😊", "correct": "happy", "options": ["happy", "sad", "angry", "scared"]},
    {"id": "e2", "emoji": "😢", "correct": "sad", "options": ["happy", "sad", "surprised", "calm"]},
    {"id": "e3", "emoji": "😠", "correct": "angry", "options": ["angry", "excited", "sleepy", "happy"]},
    {"id": "e4", "emoji": "😨", "correct": "scared", "options": ["scared", "proud", "bored", "happy"]},
    {"id": "e5", "emoji": "😲", "correct": "surprised", "options": ["calm", "surprised", "sad", "angry"]},
    {"id": "e6", "emoji": "😌", "correct": "calm", "options": ["calm", "angry", "scared", "sad"]},
    {"id": "e7", "emoji": "😴", "correct": "tired", "options": ["tired", "excited", "angry", "proud"]},
    {"id": "e8", "emoji": "🥳", "correct": "excited", "options": ["excited", "sad", "tired", "scared"]},
]


@router.get("/emotion-game/question")
def get_emotion_question():
    q = random.choice(EMOTION_QUESTIONS)
    options = q["options"][:]
    random.shuffle(options)
    return {"question_id": q["id"], "emoji": q["emoji"], "options": options}


@router.post("/emotion-game/answer")
def answer_emotion_question(answer: schemas.EmotionAnswer, db: Session = Depends(get_db)):
    question = next((q for q in EMOTION_QUESTIONS if q["id"] == answer.question_id), None)
    if not question:
        return {"correct": False, "message": "Let's try a fresh question!"}

    is_correct = answer.selected_emotion == question["correct"]

    session = models.GameSession(
        patient_id=answer.patient_id,
        game_type="emotion_recognition",
        score=1 if is_correct else 0,
    )
    db.add(session)
    db.commit()

    if is_correct:
        return {"correct": True, "message": "Yes! That's exactly right. 🎉"}
    return {
        "correct": False,
        "message": f"Good try! That face usually means '{question['correct']}'. Let's practice more.",
    }