from pydantic import BaseModel

class UserCreate(BaseModel):
    username: str
    password: str
    first_name: str | None = None
    last_name: str | None = None
    role: str = "doctor"

class UserUpdate(BaseModel):
    username: str | None = None
    password: str | None = None
    first_name: str | None = None
    last_name: str | None = None
    role: str | None = None

class UserResponse(BaseModel):
    id: int
    username: str
    first_name: str | None
    last_name: str | None
    role: str

    class Config:
        from_attributes = True
