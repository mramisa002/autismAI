"""
Patients Router — নতুন ইউজার প্রোফাইল তৈরি করে (অনবোর্ডিং)
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db

router = APIRouter(prefix="/api", tags=["patients"])


@router.post("/patients", response_model=schemas.PatientOut)
def create_patient(data: schemas.PatientCreate, db: Session = Depends(get_db)):
    patient = models.Patient(name=data.name, age=data.age, condition_focus=data.condition_focus)
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return patient


@router.get("/patients/{patient_id}", response_model=schemas.PatientOut)
def get_patient(patient_id: int, db: Session = Depends(get_db)):
    patient = db.query(models.Patient).filter_by(id=patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient