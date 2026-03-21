from datetime import datetime
from pydantic import BaseModel
from app.schemas.condition import ConditionResponse
from app.schemas.medication import MedicationResponse

class PatientCreate(BaseModel):
    first_name: str
    last_name: str
    age: int
    gender: str

class PatientResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    age: int
    gender: str
    created_at: datetime
    conditions: list[ConditionResponse] = []
    medications: list[MedicationResponse] = []

    class Config:
        from_attributes = True

