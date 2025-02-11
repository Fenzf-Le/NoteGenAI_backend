from pydantic import BaseModel, EmailStr

class User(BaseModel):
    username: str
    email: EmailStr
    password: str
    confirm_password: str
    isAdmin: bool = False
    role: str = "normal"
    profile_picture: str = ""

class LoginRequest(BaseModel):
    identifier: str  # Can be email or username
    password: str
