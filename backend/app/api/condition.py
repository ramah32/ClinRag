from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.models.condition import Condition
from app.models.patient import Patient
from app.api.auth import get_current_user
from app.models.user import User
from app.schemas.condition import ConditionCreate

router = APIRouter()


@router.post("/patients/{patient_id}/conditions")
def add_condition(patient_id: int, condition: ConditionCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role not in ["doctor", "admin"]:
        raise HTTPException(status_code=403, detail="Forbidden: Only doctors and administrators can add conditions")
    
    # Check patient exists
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    name_label = f"Dr. {current_user.last_name}" if current_user.last_name else current_user.username

    db_condition = Condition(
        name=condition.name,
        diagnosed_at=condition.diagnosed_at,
        notes=condition.notes,
        patient_id=patient_id,
        created_by_name=name_label
    )

    db.add(db_condition)
    db.commit()
    db.refresh(db_condition)

    return db_condition


@router.delete("/patients/{patient_id}/conditions/{condition_id}")
def delete_condition(patient_id: int, condition_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role not in ["doctor", "admin"]:
        raise HTTPException(status_code=403, detail="Forbidden: Only doctors and administrators can delete conditions")

    condition = db.query(Condition).filter(Condition.id == condition_id, Condition.patient_id == patient_id).first()
    if not condition:
        raise HTTPException(status_code=404, detail="Condition not found")
    
    db.delete(condition)
    db.commit()
    return {"message": "Condition deleted successfully"}