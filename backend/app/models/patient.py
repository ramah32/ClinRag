from sqlalchemy import Column, Integer, String, DateTime, Date
from sqlalchemy.orm import relationship
from datetime import datetime
from datetime import date
from app.db.database import Base


class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)

    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)

    date_of_birth = Column(Date, nullable=False)
    gender = Column(String, nullable=False)

    @property
    def age(self):
        today = date.today()
        return today.year - self.date_of_birth.year - ((today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day))

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    conditions = relationship("Condition", back_populates="patient", cascade="all, delete")
    medications = relationship("Medication", back_populates="patient", cascade="all, delete")
    ai_reports = relationship("AIReport", back_populates="patient", cascade="all, delete")