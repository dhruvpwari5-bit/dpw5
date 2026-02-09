from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class UserCreate(BaseModel):
    email: EmailStr
    full_name: str
    password: str = Field(min_length=8)


class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    role: str
    is_verified: bool


class EventCreate(BaseModel):
    name: str
    location: str
    starts_at: datetime | None = None


class EventOut(BaseModel):
    id: int
    name: str
    location: str
    status: str


class PenaltyCreate(BaseModel):
    session_id: int
    user_id: int
    reason: str
    penalty_ms: int


class AuditOut(BaseModel):
    id: int
    action: str
    entity_type: str
    entity_id: str
    created_at: datetime
