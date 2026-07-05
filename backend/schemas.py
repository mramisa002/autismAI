"""
Pydantic Schemas — API রিকোয়েস্ট ও রেসপন্সের গঠন যাচাই করার জন্য।
এগুলো ডেটাবেস মডেল থেকে আলাদা: এগুলো বলে দেয় বাইরের দুনিয়া
(ব্রাউজার/ফ্রন্টএন্ড) থেকে কী ডেটা আসতে বা যেতে পারবে।
"""
from typing import List, Optional

from pydantic import BaseModel, Field


# ---------- Patient ----------
class PatientCreate(BaseModel):
    name: str
    age: Optional[int] = None
    condition_focus: str = Field(
        default="general",
        description="autism | adhd | anxiety | learning_disability | general",
    )


class PatientOut(BaseModel):
    id: int
    name: str
    age: Optional[int] = None
    condition_focus: str

    class Config:
        from_attributes = True


# ---------- Daily Check-in ----------
class DailyCheckIn(BaseModel):
    patient_id: int
    mood: str
    anxiety_level: int = Field(ge=1, le=10)
    sensory_overload: bool = False


class CheckInResponse(BaseModel):
    status: str
    message: str
    recommended_action: str


# ---------- Task Coach ----------
class TaskHelp(BaseModel):
    patient_id: int
    task_name: str
    is_confused: bool = False


class CoachResponse(BaseModel):
    ai_coach: str
    steps: List[str]


# ---------- Emotion Recognition Game ----------
class EmotionAnswer(BaseModel):
    patient_id: int
    question_id: str
    selected_emotion: str


# ---------- Focus Timer ----------
class FocusSessionStart(BaseModel):
    patient_id: int
    focus_minutes: int = Field(default=10, ge=1, le=60)


class FocusSessionComplete(BaseModel):
    patient_id: int
    completed: bool
    actual_minutes: int = Field(ge=0)


# ---------- Social Story ----------
class SocialStoryRequest(BaseModel):
    patient_id: int
    situation: str


# ---------- Progress ----------
class ProgressOut(BaseModel):
    xp: int
    level: int
    streak_days: int
    badges: List[str]