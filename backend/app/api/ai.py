from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.services.llm_service import call_llm
from app.services.formatter import format_clinical_case
from app.services.patient_service import get_patient_by_id
from app.db.deps import get_db
from app.rag.rag import generate_context


router = APIRouter(prefix="/ai", tags=["AI"])


class AnalyzeRequest(BaseModel):
    patient_id: int
    symptoms: list[str]
    diagnosis: str
    proposed_medications: list[str]


@router.post("/analyze")
def analyze(request: AnalyzeRequest, db: Session = Depends(get_db)):
    patient = get_patient_by_id(db, request.patient_id)
    if not patient:
        return {"error": "Patient not found"}
        
    context = generate_context(
        request.symptoms,
        request.diagnosis,
        request.proposed_medications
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