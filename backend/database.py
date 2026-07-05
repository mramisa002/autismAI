"""
Database Configuration
এখানে আমরা ডেটাবেসের সাথে সংযোগ তৈরি করছি।
ডিফল্ট হিসেবে লোকাল SQLite ব্যবহার হয় (কোনো সেটআপ লাগে না)।
Railway/Render-এ ডিপ্লয় করার সময় শুধু DATABASE_URL env variable
বসিয়ে দিলেই এটা PostgreSQL-এ চলে যাবে, কোড বদলাতে হবে না।
"""
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./neurosupport.db")

# SQLite-এর জন্য এই আর্গুমেন্টটা লাগে, PostgreSQL-এর জন্য লাগে না
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """প্রতিটা API রিকোয়েস্টের জন্য একটা আলাদা ডেটাবেস সেশন খুলে দেয়,
    কাজ শেষ হলে নিজে থেকেই বন্ধ করে দেয়।"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()