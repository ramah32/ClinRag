from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.models.medication import Medication
from app.models.patient import Patient
from app.schemas.medication import MedicationCreate
from app.api.auth import get_current_user
from app.models.user import User

router = APIRouter()


@router.post("/patients/{patient_id}/medications")
def add_medication(patient_id: int, medication: MedicationCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role not in ["doctor", "admin"]:
        raise HTTPException(status_code=403, detail="Forbidden: Only doctors and administrators can add medications")

    # Check patient exists
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    name_label = f"Dr. {current_user.last_name}" if current_user.last_name else current_user.username

    db_medication = Medication(
        name=medication.name,
        dosage=medication.dosage,
        frequency=medication.frequency,
        start_date=medication.start_date,
        end_date=medication.end_date,
        notes=medication.notes,
        patient_id=patient_id,
        created_by_name=name_label
    )

    db.add(db_medication)
    db.commit()
    db.refresh(db_medication)

    return db_medication


@router.delete("/patients/{patient_id}/medications/{med_id}")
def delete_medication(patient_id: int, med_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role not in ["doctor", "admin"]:
        raise HTTPException(status_code=403, detail="Forbidden: Only doctors and administrators can delete medications")

    med = db.query(Medication).filter(Medication.id == med_id, Medication.patient_id == patient_id).first()
    if not med:
        raise HTTPException(status_code=404, detail="Medication not found")
    
    db.delete(med)
    db.commit()
    return {"message": "Medication deleted successfully"}