import datetime
from typing import List, Optional
from pydantic import BaseModel, EmailStr, Field

# --- User Schemas ---
class UserBase(BaseModel):
    username: str
    email: EmailStr

class UserCreate(UserBase):
    password: str = Field(..., min_length=6, description="Password must be at least 6 characters long")

class UserLogin(BaseModel):
    username: str
    password: str

class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime.datetime

    class Config:
        from_attributes = True


# --- Auth Schemas ---
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None


# --- PII Entity Schemas ---
class PiiEntityBase(BaseModel):
    entity_type: str
    entity_value: str
    start_char: int
    end_char: int
    confidence: float

class PiiEntityCreate(PiiEntityBase):
    pass

class PiiEntityResponse(PiiEntityBase):
    id: int
    scan_log_id: int

    class Config:
        from_attributes = True


# --- Scan Log Schemas ---
class ScanLogBase(BaseModel):
    filename: str
    file_type: str
    file_size: int

class ScanLogCreate(ScanLogBase):
    user_id: Optional[int] = None
    pii_count: int
    status: str

class ScanLogResponse(ScanLogBase):
    id: int
    user_id: Optional[int]
    pii_count: int
    status: str
    scanned_at: datetime.datetime
    entities: List[PiiEntityResponse] = []

    class Config:
        from_attributes = True


# --- Custom Responses ---
class ScanSummaryResponse(BaseModel):
    total_scanned: int
    total_pii: int
    pii_by_type: dict
    recent_scans: List[ScanLogResponse]


class RedactRequest(BaseModel):
    redaction_char: str = "*"
    redact_all: bool = True
    selected_types: Optional[List[str]] = None  # Specific PII categories to redact, e.g. ["AADHAAR", "EMAIL"]


class RedactResponse(BaseModel):
    message: str
    redacted_filename: str
    redacted_file_url: str
    pii_redacted_count: int
