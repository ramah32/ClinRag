from app.models.patient import Patient

def get_patient_by_id(db, patient_id: int):
    return db.query(Patient).filter(Patient.id == patient_id).first()