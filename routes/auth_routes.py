from fastapi import APIRouter, HTTPException, Query
from models.user_model import User, LoginRequest
from services.auth_service import get_hashed_password, create_access_token, verify_password, send_confirmation_email
from database.database import db

router = APIRouter()

@router.post("/register")
def register(user: User):
    if user.password != user.confirm_password:
        raise HTTPException(status_code=400, detail="Passwords do not match")
    if db.users.find_one({"email": user.email}) or db.users.find_one({"username": user.username}):
        raise HTTPException(status_code=400, detail="Email or username already registered")
    user.password = get_hashed_password(user.password)
    user.confirmation = False  # Set confirmation to false initially
    db.users.insert_one(user.dict())
    send_confirmation_email(user.email)
    return {"message": "User registered successfully. Please check your email for confirmation."}

@router.post("/login")
def login(request: LoginRequest):
    db_user = db.users.find_one({"$or": [{"email": request.identifier}, {"username": request.identifier}]})
    if not db_user or not verify_password(request.password, db_user["password"]):
        raise HTTPException(status_code=400, detail="Invalid credentials")
    if not db_user.get("confirmation", False):
        raise HTTPException(status_code=403, detail="Please confirm your email before logging in")
    return {"access_token": create_access_token({"sub": db_user["email"]}), "token_type": "bearer"}

@router.get("/confirm-email")
def confirm_email(email: str = Query(...)):
    db_user = db.users.find_one({"email": email})
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    db.users.update_one({"email": email}, {"$set": {"confirmation": True}})
    return {"message": "Email confirmed successfully. You can now log in."}