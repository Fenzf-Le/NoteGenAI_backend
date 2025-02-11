from passlib.context import CryptContext
from datetime import datetime, timedelta
import jwt, smtplib
from email.mime.text import MIMEText
from database.database import db
from dotenv import load_dotenv
import os

load_dotenv()

SECRET_KEY = os.getenv('SECRET_KEY')
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_hashed_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def send_confirmation_email(email: str):
    sender_email = "your_email@example.com"
    receiver_email = email
    confirmation_link = f"http://localhost:5000/auth/confirm-email?email={email}"
    message = MIMEText(f"Thank you for registering. Please confirm your email by clicking the link: {confirmation_link}")
    message["Subject"] = "Confirm Your Email"
    message["From"] = sender_email
    message["To"] = receiver_email
    try:
        with smtplib.SMTP("smtp.example.com", 587) as server:
            server.starttls()
            server.login(sender_email, "your_email_password")
            server.sendmail(sender_email, receiver_email, message.as_string())
    except Exception as e:
        print("Error sending email:", e)