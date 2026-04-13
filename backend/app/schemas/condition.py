from pydantic import BaseModel
from datetime import datetime


class ConditionCreate(BaseModel):
    name: str
    diagnosed_at: datetime | None = None
    notes: str | None = None

class ConditionResponse(BaseModel):
    id: int
    name: str
    patient_id: int
    diagnosed_at: datetime | None = None
    notes: str | None = None
    created_by_name: str | None = None

    class Config:
        from_attributes = True