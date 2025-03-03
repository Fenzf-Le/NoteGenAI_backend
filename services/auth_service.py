from passlib.context import CryptContext
from datetime import datetime, timedelta
import jwt, smtplib, os
from email.mime.text import MIMEText
from dotenv import load_dotenv
from fastapi import HTTPException, status
from database.database import db
from utils.response import create_response

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_hashed_password(password: str) -> str:
    """Mã hóa mật khẩu bằng bcrypt"""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Kiểm tra mật khẩu có khớp không"""
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: timedelta = None):
    """Tạo access token JWT"""
    try:
        to_encode = data.copy()
        expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
        to_encode.update({"exp": expire})
        token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return create_response(
            status_code=200,
            status_text="success",
            message="Tạo access token thành công",
            data={"access_token": token, "token_type": "bearer"}
        )
    except Exception as e:
        return create_response(
            status_code=500,
            status_text="error",
            message=f"Lỗi khi tạo token: {str(e)}"
        )

def send_confirmation_email(email: str):
    """Gửi email xác nhận, đảm bảo response chuẩn nếu lỗi xảy ra"""
    sender_email = os.getenv("SMTP_SENDER_EMAIL")
    sender_password = os.getenv("SMTP_SENDER_PASSWORD")
    smtp_server = os.getenv("SMTP_SERVER")
    smtp_port = int(os.getenv("SMTP_PORT", 587))

    if not sender_email or not sender_password or not smtp_server:
        return create_response(
            status_code=500,
            status_text="error",
            message="Thiếu cấu hình SMTP, không thể gửi email xác nhận"
        )

    receiver_email = email
    # confirmation_link = f"http://localhost:5000/auth/confirm-email?email={email}"
    confirmation_link = f"https://notegenai-backend.onrender.com/auth/confirm-email?email={email}"

    message = MIMEText(f"Xác nhận email của bạn bằng cách nhấn vào link sau: {confirmation_link}")
    message["Subject"] = "Xác nhận đăng ký tài khoản"
    message["From"] = sender_email
    message["To"] = receiver_email

    try:
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, receiver_email, message.as_string())
        return create_response(
            status_code=200,
            status_text="success",
            message=f"Email xác nhận đã được gửi đến {receiver_email}"
        )
    except Exception as e:
        return create_response(
            status_code=500,
            status_text="error",
            message=f"Lỗi khi gửi email: {str(e)}"
        )
