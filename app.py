from fastapi import FastAPI, Depends, HTTPException, Security
from fastapi.security import OAuth2PasswordBearer
from routes.auth_routes import router as auth_router
from routes.ai_routes import router as ai_router
from database.database import init_db, db
import uvicorn
from utils.security import get_current_user

app = FastAPI()

# Initialize database
init_db()

# Include authentication and other routes
app.include_router(auth_router, prefix="/auth")
app.include_router(ai_router, prefix="/ai", dependencies=[Depends(get_current_user)])
# app.include_router(folder_router)
# app.include_router(item_router)
# app.include_router(trash_router)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=5000)