import requests
from datetime import datetime
import uuid
from database.database import db

VIETQR_API_URL = "https://api.vietqr.io/v2/generate"

def generate_vietqr(bank_account: str, bank_id: str, amount: int, note: str) -> dict:
    """Tạo mã QR VietQR với mã xác nhận unique"""
    confirmation_code = str(uuid.uuid4())[:8]  # Sinh mã xác nhận ngẫu nhiên (8 ký tự)
    updated_note = f"{note} {confirmation_code}"  # Thêm mã vào ghi chú
    
    payload = {
        "accountNo": bank_account,
        "accountName": "Recipient Name",
        "acqId": bank_id,
        "amount": amount,
        "addInfo": updated_note,
        "format": "png"
    }

    try:
        response = requests.post(VIETQR_API_URL, json=payload)
        response.raise_for_status()  # Kiểm tra lỗi HTTP
        data = response.json()

        if "data" in data and "qrCode" in data["data"] and "qrDataURL" in data["data"]:
            return {
                "qr_text": data["data"]["qrCode"],
                "qr_image": data["data"]["qrDataURL"],
                "confirmation_code": confirmation_code
            }
    except requests.RequestException as e:
        print(f"Lỗi API VietQR: {e}")
    
    return None  # Trả về None nếu có lỗi

def save_payment_history(user_id: str, bank_account: str, bank_id: str, amount: int, note: str, qr_code: dict):
    """Lưu lịch sử thanh toán với mã xác nhận"""
    if not qr_code or "confirmation_code" not in qr_code:
        raise ValueError("Không thể lưu giao dịch: Thiếu mã xác nhận")

    payment = {
        "user_id": str(user_id),  # Đảm bảo lưu dưới dạng chuỗi
        "amount": amount,
        "note": note,
        "bank_account": bank_account,
        "bank_id": bank_id,
        "qr_code": qr_code,
        "confirmation_code": qr_code["confirmation_code"],
        "status": "pending",
        "created_at": datetime.utcnow(),
        "completed_at": None
    }
    db.payments.insert_one(payment)
