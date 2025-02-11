from pydantic import BaseModel, EmailStr
from typing import Optional
class User(BaseModel):
    username: str
    email: EmailStr
    password: str
    confirm_password: str
    isAdmin: bool = False
    role: str
    profile_picture: Optional[str] = ""
    created_at: Optional[str] = None
    confirmation: bool = False

class LoginRequest(BaseModel):
    identifier: str  # Can be email or username
    password: str