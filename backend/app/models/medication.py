from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from app.db.database import Base


class Medication(Base):
    __tablename__ = "medications"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String, nullable=False)

    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    dosage = Column(String, nullable=True)
    frequency = Column(String, nullable=True)
    start_date = Column(DateTime, nullable=True)
    end_date = Column(DateTime, nullable=True)
    notes = Column(String, nullable=True)
    created_by_name = Column(String, nullable=True)

    # Relationship
    patient = relationship("Patient", back_populates="medications")