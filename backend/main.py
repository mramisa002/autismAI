"""
Main Application — আমাদের FastAPI অ্যাপের মূল প্রবেশদ্বার।
এটা API রুটগুলো চালু করে এবং একই সাথে ফ্রন্টএন্ড (HTML/CSS/JS) সার্ভ করে,
তাই পুরো প্রজেক্টটা একটামাত্র ডিপ্লয়মেন্টে চলে (Railway/Render-এ যেমনটা
তুমি আগে করেছ)।
"""
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

import models  # noqa: F401  (create_all-এর আগে মডেলগুলো রেজিস্টার হওয়া দরকার)
from database import Base, engine
from routers import coaching, patients, progress, wellbeing

# টেবিলগুলো তৈরি করে দেয় (যদি আগে থেকে না থাকে)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="NeuroSupport AI",
    description="Backend for an Autism, ADHD, Anxiety & Learning Disability support platform",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # প্রোডাকশনে তোমার আসল ফ্রন্টএন্ড ডোমেইন বসিয়ে দিও
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(patients.router)
app.include_router(wellbeing.router)
app.include_router(coaching.router)
app.include_router(progress.router)


@app.get("/api")
def api_home():
    return {"message": "NeuroSupport AI backend is ready! 🚀"}


# ফ্রন্টএন্ড (static HTML/CSS/JS) সার্ভ করা হচ্ছে।
# __file__ থেকে path বানানো হয়েছে যাতে যেই ফোল্ডার থেকেই uvicorn চালাও না কেন কাজ করে।
FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")