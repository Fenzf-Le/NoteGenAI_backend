from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime
from models.payment_model import PaymentRequest
from services.vietqr_service import generate_vietqr, save_payment_history
from database.database import db
from utils.response import create_response
from utils.security import get_current_user
from typing import Optional

router = APIRouter()

@router.post("/vietqr/generate")
def create_vietqr_payment(payment: PaymentRequest, user=Depends(get_current_user)):
    """Tạo mã QR thanh toán và lưu lịch sử"""
    qr_code = generate_vietqr(payment.bank_account, payment.bank_id, payment.amount, payment.note)
    if not qr_code:
        return create_response(400, "error", "Không thể tạo mã VietQR")

    save_payment_history(str(user["_id"]), payment.bank_account, payment.bank_id, payment.amount, payment.note, qr_code)
    
    return create_response(200, "success", "Tạo mã QR thành công", {"qr_code": qr_code})

@router.get("/vietqr/history")
def get_payment_history(user=Depends(get_current_user), user_id: Optional[str] = None):
    """Lấy lịch sử thanh toán của một người dùng hoặc toàn bộ người dùng nếu user_id='all'."""
    query = {} if user_id == "all" else {"user_id": str(user_id or user["_id"])}    
    payments = list(db.payments.find(query))   
    # Chuyển ObjectId thành chuỗi
    for payment in payments:
        payment["_id"] = str(payment["_id"])    
    return create_response(200, "success", "Lịch sử thanh toán", payments)


@router.post("/vietqr/confirm-payment")
def confirm_payment(confirmation_code: str, user=Depends(get_current_user)):
    """Xác nhận thanh toán bằng mã trong nội dung ghi chú"""
    payment = db.payments.find_one({"confirmation_code": confirmation_code, "status": "pending"})
    
    if not payment:
        return create_response(400, "error", "Không tìm thấy giao dịch hoặc đã xác nhận trước đó")

    db.payments.update_one(
        {"confirmation_code": confirmation_code},
        {"$set": {"status": "completed", "completed_at": datetime.utcnow()}}
    )
    
    return create_response(200, "success", "Giao dịch đã được xác nhận")
