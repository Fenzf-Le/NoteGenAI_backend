from fastapi import APIRouter, Depends
import datetime
from models.payment_model import PaymentRequest
from services.vietqr_service import generate_vietqr, save_payment_history
from database.database import db
from utils.response import create_response
from utils.security import get_current_user

router = APIRouter()

@router.post("/vietqr/generate")
def create_vietqr_payment(payment: PaymentRequest, user=Depends(get_current_user)):
    """Tạo mã QR thanh toán và lưu lịch sử"""
    qr_code = generate_vietqr(payment.bank_account, payment.bank_id, payment.amount, payment.note)
    if not qr_code:
        return create_response(400, "error", "Không thể tạo mã VietQR")

    save_payment_history(user["_id"], payment.bank_account, payment.bank_id, payment.amount, payment.note, qr_code)
    
    return create_response(200, "success", "Tạo mã QR thành công", {"qr_code": qr_code})

@router.get("/vietqr/history")
def get_payment_history(user=Depends(get_current_user)):
    """Lấy lịch sử thanh toán của người dùng"""
    payments = list(db.payments.find({"user_id": user["_id"]}, {"_id": 0}))
    for payment in payments:
        # payment["_id"] = str(payment["_id"])
        payment["user_id"] = str(payment["user_id"])
    return create_response(200, "success", "Lịch sử thanh toán", payments)

@router.post("/vietqr/confirm-payment")
def confirm_payment(transaction_id: str, user=Depends(get_current_user)):
    """Xác nhận thanh toán (Có thể tích hợp với webhook từ ngân hàng) (chưa confirm tự động được, phải confirm bằng tay)"""
    result = db.payments.update_one(
        {"user_id": user["_id"], "transaction_id": transaction_id},
        {"$set": {"status": "completed", "completed_at": datetime.utcnow()}}
    )
    if result.modified_count == 0:
        return create_response(400, "error", "Không tìm thấy giao dịch hoặc đã xác nhận trước đó")

    return create_response(200, "success", "Giao dịch đã được xác nhận")
