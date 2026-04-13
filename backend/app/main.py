from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import patient as patient_api, condition as condition_api, medication as medication_api, ai as ai_api, auth as auth_api
from app.db.database import engine, Base
from app.models import patient as patient_model, condition, medication

app = FastAPI()

# Create tables
Base.metadata.create_all(bind=engine)

# Routers
app.include_router(patient_api.router, prefix="/api/v1")
app.include_router(condition_api.router, prefix="/api/v1")
app.include_router(medication_api.router, prefix="/api/v1")
app.include_router(ai_api.router, prefix="/api/v1")
app.include_router(auth_api.router, prefix="/api/v1/auth", tags=["Auth"])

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