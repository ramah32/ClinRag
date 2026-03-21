from pydantic import BaseModel
from typing import List, Optional

class DecisionSupportRequest(BaseModel):
    patient_id: int
    symptoms: List[str]
    diagnosis: Optional[str] = None
    proposed_medications: Optional[List[str]] = []

class DecisionSupportResponse(BaseModel):
    assessment: str
    alternative_diagnoses: List[str]
    treatment_evaluation: str
    recommendations: List[str]