from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.db.deps import get_db
from app.models.patient import Patient
from app.schemas.patient import PatientCreate, PatientResponse, PatientUpdate
from app.models import patient as patient_model
from app.services.patient_service import get_patient_by_id
from app.api.auth import get_current_user
from app.models.user import User

router = APIRouter()

@router.get("/patients", response_model=list[PatientResponse])
def get_all_patients(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Patient).all()


@router.post("/patients", response_model=PatientResponse)
def create_patient(patient: PatientCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role not in ["doctor", "admin"]:
        raise HTTPException(status_code=403, detail="Forbidden: Only doctors and administrators can create patient profiles")
        
    db_patient = patient_model.Patient(
        first_name=patient.first_name,
        last_name=patient.last_name,
        date_of_birth=patient.date_of_birth,
        gender=patient.gender
    )
    db.add(db_patient)
    db.commit()
    db.refresh(db_patient)
    return db_patient

@router.put("/patients/{patient_id}", response_model=PatientResponse)
def update_patient(patient_id: int, patient_update: PatientUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role not in ["doctor", "admin"]:
        raise HTTPException(status_code=403, detail="Forbidden: Only doctors and administrators can update patient profiles")
        
    db_patient = get_patient_by_id(db, patient_id)
    if not db_patient:
        raise HTTPException(status_code=404, detail="Patient not found")
        
    if patient_update.first_name is not None:
        db_patient.first_name = patient_update.first_name
    if patient_update.last_name is not None:
        db_patient.last_name = patient_update.last_name
    if patient_update.date_of_birth is not None:
        db_patient.date_of_birth = patient_update.date_of_birth
    if patient_update.gender is not None:
        db_patient.gender = patient_update.gender
        
    db.commit()
    db.refresh(db_patient)
    return db_patient

@router.get("/patients/{patient_id}", response_model=PatientResponse)
def get_patient(patient_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    patient = get_patient_by_id(db, patient_id)

    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    return patient