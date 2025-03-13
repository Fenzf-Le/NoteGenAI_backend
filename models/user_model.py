from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
class User(BaseModel):
    username: str
    email: EmailStr
    password: str
    confirm_password: str
    isAdmin: bool = False
    role: str
    profile_picture: Optional[str] = ""
    created_at: Optional[datetime] = None
    confirmation: bool = False

class LoginRequest(BaseModel):
    identifier: str  # Can be email or username
    password: str