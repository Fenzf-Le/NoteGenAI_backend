from fastapi import APIRouter, HTTPException
from models.user_model import User, LoginRequest
from services.auth_service import get_hashed_password, create_access_token, verify_password, send_confirmation_email
from database.database import db

router = APIRouter()

@router.post("/auth/register")
def register(user: User):
    if user.password != user.confirm_password:
        raise HTTPException(status_code=400, detail="Passwords do not match")
    if db.users.find_one({"email": user.email}) or db.users.find_one({"username": user.username}):
        raise HTTPException(status_code=400, detail="Email or username already registered")
    user.password = get_hashed_password(user.password)
    db.users.insert_one(user.dict())
    send_confirmation_email(user.email)
    return {"message": "User registered successfully. Please check your email for confirmation."}

@router.post("/auth/login")
def login(request: LoginRequest):
    db_user = db.users.find_one({"$or": [{"email": request.identifier}, {"username": request.identifier}]})
    if not db_user or not verify_password(request.password, db_user["password"]):
        raise HTTPException(status_code=400, detail="Invalid credentials")
    return {"access_token": create_access_token({"sub": db_user["email"]}), "token_type": "bearer"}
