from pydantic import BaseModel
from datetime import datetime

class AIReportResponse(BaseModel):
    id: int
    patient_id: int
    symptoms: str | None
    diagnosis: str | None
    proposed_medications: str | None
    report_text: str
    created_at: datetime

    class Config:
        from_attributes = True
