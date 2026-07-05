"""
SQLAlchemy ORM Models — ডেটাবেসের টেবিলগুলোর গঠন
(এগুলো অনেকটা C-এর struct এর মতো, কিন্তু এগুলো সরাসরি ডেটাবেস টেবিলে ম্যাপ হয়)
"""
from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from database import Base


class Patient(Base):
    """একজন ব্যবহারকারীর প্রোফাইল (নাম শুধু ভালোবেসে ডাকার জন্য, কোনো sensitive data না)"""

    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    age = Column(Integer, nullable=True)
    # autism | adhd | anxiety | learning_disability | general
    condition_focus = Column(String, default="general")
    created_at = Column(DateTime, default=datetime.utcnow)

    checkins = relationship("CheckIn", back_populates="patient", cascade="all, delete-orphan")
    game_sessions = relationship("GameSession", back_populates="patient", cascade="all, delete-orphan")
    progress = relationship("Progress", back_populates="patient", uselist=False, cascade="all, delete-orphan")


class CheckIn(Base):
    """দৈনিক মন-মেজাজ চেক-ইন"""

    __tablename__ = "checkins"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"))
    mood = Column(String)
    anxiety_level = Column(Integer)
    sensory_overload = Column(Boolean, default=False)
    alert_triggered = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    patient = relationship("Patient", back_populates="checkins")


class GameSession(Base):
    """প্রতিটা অ্যাক্টিভিটি/গেম খেলার লগ (emotion game, focus timer, task coach, social story)"""

    __tablename__ = "game_sessions"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"))
    game_type = Column(String)
    score = Column(Integer, default=0)
    duration_seconds = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    patient = relationship("Patient", back_populates="game_sessions")


class Progress(Base):
    """XP, লেভেল, স্ট্রিক এবং ব্যাজ — মোটিভেশন ধরে রাখার জন্য গেমিফিকেশন"""

    __tablename__ = "progress"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), unique=True)
    xp = Column(Integer, default=0)
    level = Column(Integer, default=1)
    streak_days = Column(Integer, default=0)
    last_active_date = Column(DateTime, nullable=True)
    badges = Column(String, default="")  # কমা দিয়ে আলাদা করা ব্যাজের নাম

    patient = relationship("Patient", back_populates="progress")