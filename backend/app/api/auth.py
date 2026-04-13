from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from datetime import datetime, timedelta
import jwt

router = APIRouter()

# 🔐 Change this in production
SECRET_KEY = "supersecretkey"
ALGORITHM = "HS256"


# -----------------------------
# Request Schema
# -----------------------------
class LoginRequest(BaseModel):
    username: str
    password: str


# -----------------------------
# Fake user (for MVP)
# -----------------------------
# Replace this later with DB
FAKE_USER = {
    "username": "doctor",
    "password": "1234",
    "id": 1
}


# -----------------------------
# JWT Generator
# -----------------------------
def create_token(user_id: int):
    payload = {
        "sub": str(user_id),
        "exp": datetime.utcnow() + timedelta(hours=2)
    }

    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


# -----------------------------
# Login Endpoint
# -----------------------------
@router.post("/login")
def login(data: LoginRequest):
    # Simple authentication
    if (
        data.username != FAKE_USER["username"] or
        data.password != FAKE_USER["password"]
    ):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_token(FAKE_USER["id"])

    return {
        "access_token": token,
        "token_type": "bearer"
    }