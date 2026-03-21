from pydantic import BaseModel
from datetime import datetime


class MedicationCreate(BaseModel):
    name: str
    dosage: str | None = None
    start_date: datetime | None = None
    notes: str | None = None

class MedicationResponse(BaseModel):
    id: int
    name: str
    dosage: str | None = None
    start_date: datetime | None = None
    notes: str | None = None

    class Config:
        from_attributes = True