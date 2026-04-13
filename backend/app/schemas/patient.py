from datetime import datetime, date
from pydantic import BaseModel
from app.schemas.condition import ConditionResponse
from app.schemas.medication import MedicationResponse
from app.schemas.ai_report import AIReportResponse

class PatientCreate(BaseModel):
    first_name: str
    last_name: str
    date_of_birth: date
    gender: str

class PatientUpdate(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    date_of_birth: date | None = None
    gender: str | None = None

class PatientResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    date_of_birth: date
    age: int
    gender: str
    created_at: datetime
    conditions: list[ConditionResponse] = []
    medications: list[MedicationResponse] = []
    ai_reports: list[AIReportResponse] = []

    class Config:
        from_attributes = True
