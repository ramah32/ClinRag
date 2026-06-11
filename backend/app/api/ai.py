from typing import List, Optional
from types import SimpleNamespace
from datetime import datetime
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.services.llm_service import call_llm
from app.services.formatter import format_clinical_case
from app.services.patient_service import get_patient_by_id
from app.db.deps import get_db
from app.rag.rag import generate_context
from app.api.auth import get_current_user
from app.models.user import User



router = APIRouter(prefix="/ai", tags=["AI"])


class AnalyzeRequest(BaseModel):
    patient_id: int
    symptoms: list[str]
    diagnosis: str
    proposed_medications: list[str]


class ConditionSchema(BaseModel):
    name: str
    diagnosed_at: Optional[str] = None
    notes: Optional[str] = None


class MedicationSchema(BaseModel):
    name: str
    dosage: Optional[str] = None
    frequency: Optional[str] = None


class StandalonePatientSchema(BaseModel):
    age: int
    gender: str
    conditions: List[ConditionSchema] = Field(default_factory=list)
    medications: List[MedicationSchema] = Field(default_factory=list)


class StandaloneAnalyzeRequest(BaseModel):
    patient: StandalonePatientSchema
    symptoms: List[str] = Field(default_factory=list)
    diagnosis: Optional[str] = None
    proposed_medications: List[str] = Field(default_factory=list)


@router.post("/analyze")
def analyze(request: AnalyzeRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role not in ["doctor", "admin"]:
        raise HTTPException(status_code=403, detail="Forbidden: Only doctors and administrators can access decision support tools")

    patient = get_patient_by_id(db, request.patient_id)
    if not patient:
        return {"error": "Patient not found"}
        
    patient_conditions = [c.name for c in patient.conditions] if patient.conditions else []
    patient_meds = [m.name for m in patient.medications] if patient.medications else []

    context = generate_context(
        symptoms=request.symptoms,
        diagnosis=request.diagnosis,
        medications=request.proposed_medications,
        patient_conditions=patient_conditions,
        patient_meds=patient_meds
    )
    prompt = format_clinical_case(
        patient=patient,
        symptoms=request.symptoms,
        diagnosis=request.diagnosis,
        proposed_medications=request.proposed_medications,
        context=context
    )
    result = call_llm(prompt)

    # Save the report to DB
    from app.models.ai_report import AIReport
    new_report = AIReport(
        patient_id=request.patient_id,
        symptoms=", ".join(request.symptoms),
        diagnosis=request.diagnosis,
        proposed_medications=", ".join(request.proposed_medications),
        report_text=result
    )
    db.add(new_report)
    db.commit()

    return {"result": result}


@router.post("/analyze/standalone")
def analyze_standalone(request: StandaloneAnalyzeRequest, current_user: User = Depends(get_current_user)):
    if current_user.role not in ["doctor", "admin"]:
        raise HTTPException(status_code=403, detail="Forbidden: Only doctors and administrators can access decision support tools")

    # Map request models to a mock object structure expected by format_clinical_case
    mock_conditions = []
    for c in request.patient.conditions:
        diagnosed_date = None
        if c.diagnosed_at:
            try:
                diagnosed_date = datetime.fromisoformat(c.diagnosed_at.replace("Z", "+00:00"))
            except Exception:
                pass
        mock_conditions.append(
            SimpleNamespace(name=c.name, diagnosed_at=diagnosed_date, notes=c.notes)
        )

    mock_medications = []
    for m in request.patient.medications:
        mock_medications.append(
            SimpleNamespace(name=m.name, dosage=m.dosage, frequency=m.frequency)
        )

    mock_patient = SimpleNamespace(
        age=request.patient.age,
        gender=request.patient.gender,
        conditions=mock_conditions,
        medications=mock_medications,
    )

    patient_conditions = [c.name for c in request.patient.conditions]
    patient_meds = [m.name for m in request.patient.medications]

    context = generate_context(
        symptoms=request.symptoms,
        diagnosis=request.diagnosis,
        medications=request.proposed_medications,
        patient_conditions=patient_conditions,
        patient_meds=patient_meds
    )

    prompt = format_clinical_case(
        patient=mock_patient,
        symptoms=request.symptoms,
        diagnosis=request.diagnosis,
        proposed_medications=request.proposed_medications,
        context=context
    )

    result = call_llm(prompt)

    return {"result": result}