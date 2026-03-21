from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.models.medication import Medication
from app.models.patient import Patient
from app.schemas.medication import MedicationCreate

router = APIRouter()


@router.post("/patients/{patient_id}/medications")
def add_medication(patient_id: int, medication: MedicationCreate, db: Session = Depends(get_db)):

    # Check patient exists
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    db_medication = Medication(
        name=medication.name,
        dosage=medication.dosage,
        frequency=medication.frequency,
        start_date=medication.start_date,
        end_date=medication.end_date,
        notes=medication.notes,
        patient_id=patient_id
    )

    db.add(db_medication)
    db.commit()
    db.refresh(db_medication)

    return db_medication