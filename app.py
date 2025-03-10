from fastapi import FastAPI, Depends, HTTPException, Security
from fastapi.security import OAuth2PasswordBearer
from routes.auth_routes import router as auth_router
from routes.ai_routes import router as ai_router
from fastapi.middleware.cors import CORSMiddleware
from database.database import init_db, db
import uvicorn
from utils.security import get_current_user
from routes.storage_routes import router as storage_router
from routes.vietqr_routes import router as vietqr_router



app = FastAPI()

# Initialize database
init_db()

# Include authentication and other routes
app.include_router(auth_router, prefix="/auth", tags=["Authentication"])
app.include_router(ai_router, prefix="/ai",tags=["Gemini AI"] , dependencies=[Depends(get_current_user)])
app.include_router(storage_router, prefix="/storage",tags=["Storage"] , dependencies=[Depends(get_current_user)])
app.include_router(vietqr_router, prefix="/api", tags=["VietQR Payments"], dependencies=[Depends(get_current_user)])


# dòng này để giúp cho các kết nối bên ngoài truy cập vào backend
origins = ["*"]
# ---------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# ---------------------------------------

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=5000)