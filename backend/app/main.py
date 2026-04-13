from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import hashlib

from app.api import patient as patient_api, condition as condition_api, medication as medication_api, ai as ai_api, auth as auth_api, user as user_api
from app.db.database import engine, Base, SessionLocal
from app.models import patient as patient_model, condition, medication, user, ai_report

app = FastAPI()

# Create tables
Base.metadata.create_all(bind=engine)

def seed_users():
    db = SessionLocal()
    try:
        if db.query(user.User).count() == 0:
            def hash_pw(pw): return hashlib.sha256(pw.encode('utf-8')).hexdigest()
            admin_user = user.User(username="admin", password_hash=hash_pw("admin"), role="admin", first_name=None, last_name=None)
            doctor_user = user.User(username="doctor", password_hash=hash_pw("1234"), role="doctor", first_name="Gregory", last_name="House")
            nurse_user = user.User(username="nurse", password_hash=hash_pw("1234"), role="nurse", first_name="Jackie", last_name="Peyton")
            db.add(admin_user)
            db.add(doctor_user)
            db.add(nurse_user)
            db.commit()
    finally:
        db.close()

seed_users()

# Routers
app.include_router(patient_api.router, prefix="/api/v1")
app.include_router(condition_api.router, prefix="/api/v1")
app.include_router(medication_api.router, prefix="/api/v1")
app.include_router(ai_api.router, prefix="/api/v1")
app.include_router(auth_api.router, prefix="/api/v1/auth", tags=["Auth"])
app.include_router(user_api.router, prefix="/api/v1")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Root test endpoint
@app.get("/")
def root():
    try:
        connection = engine.connect()
        connection.close()
        return {"message": "DB Connected Successfully ✅"}
    except Exception as e:
        return {"error": str(e)}