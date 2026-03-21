from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.models.condition import Condition
from app.models.patient import Patient
from app.schemas.condition import ConditionCreate

router = APIRouter()


@router.post("/patients/{patient_id}/conditions")
def add_condition(patient_id: int, condition: ConditionCreate, db: Session = Depends(get_db)):
    
    # Check patient exists
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    db_condition = Condition(
        name=condition.name,
        diagnosed_at=condition.diagnosed_at,
        notes=condition.notes,
        patient_id=patient_id
    )

    db.add(db_condition)
    db.commit()
    db.refresh(db_condition)

    return db_condition