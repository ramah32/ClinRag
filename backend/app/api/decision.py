from fastapi import APIRouter, HTTPException, Depends
from app.schemas.decision import DecisionSupportRequest
from app.services.formatter import format_clinical_case
from app.services.patient_service import get_patient_by_id
from app.db.deps import get_db
from sqlalchemy.orm import Session

router = APIRouter()


@router.post("/decision-support")
def decision_support(request: DecisionSupportRequest, db : Session = Depends(get_db)):

    patient = get_patient_by_id(db, request.patient_id)

    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    formatted_prompt = format_clinical_case(
        patient=patient,
        symptoms=request.symptoms,
        diagnosis=request.diagnosis,
        proposed_medications=request.proposed_medications
    )

    # 🔥 For now, just return it (testing phase)
    return {
        "llm_input": formatted_prompt
    }