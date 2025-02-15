from fastapi import FastAPI, Depends, HTTPException, Security
from fastapi.security import OAuth2AuthorizationCodeBearer
from routes.auth_routes import router as auth_router
from database.database import init_db, db
import uvicorn
import jwt
import os
from routes.ai_routes import router as ai_router

app = FastAPI()

# Initialize database
init_db()

oauth2_scheme = OAuth2AuthorizationCodeBearer(tokenUrl="auth/login")
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"

def get_current_user(token: str = Security(oauth2_scheme)):
    """Xác thực user từ Bearer Token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")

        user_data = db.users.find_one({"email": email})
        if not user_data:
            raise HTTPException(status_code=401, detail="Token không hợp lệ hoặc đã hết hạn")

        if not user_data.get("confirmation", False):
            raise HTTPException(status_code=403, detail="Email chưa được xác minh. Hãy xác minh email trước khi tiếp tục")

        return user_data
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token đã hết hạn. Vui lòng đăng nhập lại")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Token không hợp lệ")


# Include authentication and other routes
app.include_router(auth_router, prefix="/auth")
app.include_router(ai_router, prefix="/ai", dependencies=[Depends(get_current_user)])
# app.include_router(folder_router)
# app.include_router(item_router)
# app.include_router(trash_router)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=5000)