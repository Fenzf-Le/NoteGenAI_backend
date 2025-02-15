from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.security import OAuth2PasswordBearer
from routes.auth_routes import router as auth_router
from database.database import init_db
import uvicorn

app = FastAPI()

# Initialize database
init_db()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def get_current_user(token: str = Depends(oauth2_scheme)):
    user_data = db.users.find_one({"token": token})
    if not user_data:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    if not user_data.get("confirmation", False):
        raise HTTPException(status_code=403, detail="Email not verified. Please verify your email before proceeding.")
    return user_data


# Include authentication and other routes
app.include_router(auth_router, prefix="/auth")
<<<<<<< Updated upstream
=======
app.include_router(ai_router, prefix="/ai", dependencies=[Depends(get_current_user)])
>>>>>>> Stashed changes
# app.include_router(folder_router)
# app.include_router(item_router)
# app.include_router(trash_router)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=5000)