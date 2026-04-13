from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from app.db.database import Base


class Condition(Base):
    __tablename__ = "conditions"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String, nullable=False)

    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    diagnosed_at = Column(DateTime, nullable=True)
    notes = Column(String, nullable=True)
    created_by_name = Column(String, nullable=True)

    # Relationship
    patient = relationship("Patient", back_populates="conditions")

    def __repr__(self):
        return f"<Condition(id={self.id}, name='{self.name}')>"