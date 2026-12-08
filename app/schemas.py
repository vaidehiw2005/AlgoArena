from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models import DifficultyLevel


# --- Auth & User Schemas ---
class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, pattern=r"^[a-zA-Z0-9_]+$", examples=["vaidehi"])
    email: EmailStr = Field(..., examples=["vaidehi@algoarena.dev"])
    password: str = Field(..., min_length=8, max_length=128, examples=["StrongPass123"])


class UserOut(BaseModel):
    id: int
    username: str
    email: EmailStr
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"