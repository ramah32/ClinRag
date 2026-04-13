from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from datetime import datetime, timedelta
import jwt
import hashlib
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.models.user import User

router = APIRouter()

# 🔐 Change this in production
SECRET_KEY = "supersecretkey"
ALGORITHM = "HS256"

class LoginRequest(BaseModel):
    username: str
    password: str

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def create_token(user_id: int, role: str, username: str):
    payload = {
        "sub": str(user_id),
        "role": role,
        "username": username,
        "exp": datetime.utcnow() + timedelta(hours=12)
    }

    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

@router.post("/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):
    # Retrieve user from DB
    user = db.query(User).filter(User.username == data.username).first()
    
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
        
    # Check hashed password
    if user.password_hash != hash_password(data.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_token(user.id, user.role, user.username)

    return {
        "access_token": token,
        "token_type": "bearer",
        "role": user.role,
        "username": user.username
    }

from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
security = HTTPBearer()

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("username")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid auth credentials")
        return db.query(User).filter(User.username == username).first()
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Could not validate credentials")