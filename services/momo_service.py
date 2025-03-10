import requests
import json
import hashlib
import hmac
import base64
from database import payments_collection
from datetime import datetime
from dotenv import load_dotenv
import os

load_dotenv()

MOMO_PARTNER_CODE = os.getenv("MOMO_PARTNER_CODE")
MOMO_ACCESS_KEY = os.getenv("MOMO_ACCESS_KEY")
MOMO_SECRET_KEY = os.getenv("MOMO_SECRET_KEY")
MOMO_ENDPOINT = os.getenv("MOMO_ENDPOINT")

def generate_momo_qr(user_id: str, amount: int, order_info: str):
    """Tạo yêu cầu thanh toán qua MoMo"""
    request_id = str(int(datetime.now().timestamp() * 1000))
    order_id = f"{user_id}_{request_id}"
    return_url = "https://notegenai-backend.onrender.com/api/momo/return"
    notify_url = "https://notegenai-backend.onrender.com/api/momo/callback"

    # Dữ liệu yêu cầu gửi đến MoMo
    data = {
        "partnerCode": MOMO_PARTNER_CODE,
        "accessKey": MOMO_ACCESS_KEY,
        "requestId": request_id,
        "amount": str(amount),
        "orderId": order_id,
        "orderInfo": order_info,
        "returnUrl": return_url,
        "notifyUrl": notify_url,
        "requestType": "captureWallet",
    }

    # Tạo chữ ký (signature) bảo mật
    raw_signature = "&".join([
        f"accessKey={MOMO_ACCESS_KEY}",
        f"amount={data['amount']}",
        f"orderId={data['orderId']}",
        f"orderInfo={data['orderInfo']}",
        f"partnerCode={MOMO_PARTNER_CODE}",
        f"requestId={data['requestId']}",
        f"requestType={data['requestType']}"
    ])
    data["signature"] = hmac.new(
        MOMO_SECRET_KEY.encode(), raw_signature.encode(), hashlib.sha256
    ).hexdigest()

    # Gửi yêu cầu đến MoMo
    response = requests.post(MOMO_ENDPOINT, json=data, headers={"Content-Type": "application/json"})
    response_data = response.json()

    if response_data["resultCode"] == 0:
        return {
            "order_id": order_id,
            "qr_code_url": response_data["payUrl"]
        }
    else:
        return None

def save_payment_history(user_id: str, order_id: str, amount: int, status: str):
    """Lưu lịch sử thanh toán vào MongoDB"""
    payments_collection.insert_one({
        "user_id": user_id,
        "order_id": order_id,
        "amount": amount,
        "status": status,
        "timestamp": datetime.now()
    })
