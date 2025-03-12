from passlib.context import CryptContext
from datetime import datetime, timedelta
import jwt, smtplib, os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
from fastapi import HTTPException, status
from database.database import db
from utils.response import create_response

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60*24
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
        return token
    except Exception as e:
        return HTTPException(status_code=500, detail=f"Lỗi khi tạo token: {str(e)}")

def send_confirmation_email(email: str):
    """Gửi email xác nhận với giao diện HTML chuyên nghiệp"""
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
    confirmation_link = f"https://notegenai-backend.onrender.com/auth/confirm-email?email={email}"

    # 💌 **HTML Email Template**
    email_html = f"""
    <html>
    <body style="font-family: Arial, sans-serif; background-color: #f4f4f4; padding: 20px; text-align: center;">
        <div style="max-width: 600px; margin: auto; background: #ffffff; padding: 20px; border-radius: 10px; box-shadow: 0px 4px 6px rgba(0, 0, 0, 0.1);">
            <img src="https://i.imgur.com/Ou5B08c.png" alt="Logo" style="width: 100px; margin-bottom: 20px;">
            <h2 style="color: #333;">Xác nhận đăng ký tài khoản</h2>
            <p style="font-size: 16px; color: #555;">
                Chào bạn,<br>
                Cảm ơn bạn đã đăng ký tài khoản! Vui lòng xác nhận email của bạn bằng cách nhấn vào nút bên dưới:
            </p>
            <a href="{confirmation_link}" 
               style="display: inline-block; padding: 12px 20px; font-size: 16px; color: #fff; background-color: #007bff; text-decoration: none; border-radius: 5px; margin: 20px 0;">
               Xác nhận Email
            </a>
            <p style="font-size: 14px; color: #888;">
                Nếu bạn không đăng ký tài khoản này, vui lòng bỏ qua email này.
            </p>
            <hr style="border: none; height: 1px; background: #ddd;">
            <p style="font-size: 12px; color: #aaa;">
                © 2025 NoteGenAI. Mọi quyền được bảo lưu.
            </p>
        </div>
    </body>
    </html>
    """

    message = MIMEMultipart()
    message["Subject"] = "🔹 Xác nhận đăng ký tài khoản NoteGenAI"
    message["From"] = sender_email
    message["To"] = receiver_email
    message.attach(MIMEText(email_html, "html"))  # Gửi email dưới dạng HTML

    try:
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, receiver_email, message.as_string())

        return create_response(
            status_code=200,
            status_text="success",
            message=f"🎉 Email xác nhận đã được gửi đến {receiver_email}!"
        )
    except Exception as e:
        return create_response(
            status_code=500,
            status_text="error",
            message=f"⚠️ Lỗi khi gửi email: {str(e)}"
        )