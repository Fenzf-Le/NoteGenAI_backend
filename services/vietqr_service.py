import requests
from datetime import datetime
from database.database import db

VIETQR_API_URL = "https://api.vietqr.io/v2/generate"

def generate_vietqr(bank_account: str, bank_id: str, amount: int, note: str) -> dict:
    """Tạo mã QR VietQR và trả về cả text + link ảnh"""
    payload = {
        "accountNo": bank_account,
        "accountName": "Recipient Name",  # Tên tài khoản nhận
        "acqId": bank_id,
        "amount": amount,
        "addInfo": note,
        "format": "png"  # Tạo hình ảnh QR
    }
    
    response = requests.post(VIETQR_API_URL, json=payload)
    data = response.json()

    if response.status_code == 200 and "data" in data:
        return {
            "qr_text": data["data"]["qrCode"],  # Dữ liệu QR text
            "qr_image": data["data"]["qrDataURL"]  # URL ảnh QR
        }
    return None

def save_payment_history(user_id: str, bank_account: str, bank_id: str, amount: int, note: str, qr_code: str):
    """Lưu lịch sử thanh toán vào database"""
    payment = {
        "user_id": user_id,
        "amount": amount,
        "note": note,
        "bank_account": bank_account,
        "bank_id": bank_id,
        "qr_code": qr_code,
        "status": "pending",
        "created_at": datetime.utcnow(),
        "completed_at": None
    }
    db.payments.insert_one(payment)
