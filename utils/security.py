from fastapi import HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from database.database import db
from utils.response import create_response
import jwt
import os
from dotenv import load_dotenv

# Sử dụng HTTP Bearer Token thay vì OAuth2PasswordBearer
http_bearer = HTTPBearer()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"

def get_current_user(credentials: HTTPAuthorizationCredentials = Security(http_bearer)):
    """Xác thực user từ Bearer Token"""
    token = credentials.credentials  # Lấy token từ Authorization Header

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")

        user_data = db.users.find_one({"email": email})
        if not user_data:
            return create_response(
                status_code=401,
                status_text="error",
                message="Token không hợp lệ hoặc đã hết hạn"
            )

        if not user_data.get("confirmation", False):
            return create_response(
                status_code=403,
                status_text="error",
                message="Email chưa được xác minh. Hãy xác minh email trước khi tiếp tục"
            )

        return user_data
    except jwt.ExpiredSignatureError:
        return create_response(
                status_code=401,
                status_text="error",
                message="Token đã hết hạn. Vui lòng đăng nhập lại"
            )
    except jwt.InvalidTokenError:
        return create_response(
                status_code=401,
                status_text="error",
                message="Token không hợp lệ"
            )