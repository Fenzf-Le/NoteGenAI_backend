from fastapi import APIRouter, Depends, Request
from utils.security import get_current_user  # Lấy thông tin user từ token
from models.payment_model import PaymentRequest
from services.momo_service import generate_momo_qr, save_payment_history
from database import payments_collection
from bson import ObjectId
from utils.response import create_response
from fastapi.responses import HTMLResponse

router = APIRouter()

@router.post("/momo/create-payment")
def create_payment(request: PaymentRequest, user=Depends(get_current_user)):
    """Tạo yêu cầu thanh toán và trả về QR Code MoMo (**lỗi, đừng động vào**)"""
    payment = generate_momo_qr(user["_id"], request.amount, request.order_info)
    if not payment:
        return create_response(400, "error", "Không thể tạo yêu cầu thanh toán")

    save_payment_history(user["_id"], payment["order_id"], request.amount, "pending")

    return create_response(200, "success", "Tạo yêu cầu thanh toán thành công", data=payment)

@router.post("/momo/callback")
def momo_callback(data: dict):
    """Xử lý phản hồi từ MoMo (callback sau khi thanh toán) (**lỗi, đừng động vào**)"""
    order_id = data.get("orderId")
    result_code = data.get("resultCode")

    payment = payments_collection.find_one({"order_id": order_id})
    if not payment:
        return create_response(404, "error", "Không tìm thấy giao dịch")

    status = "success" if result_code == 0 else "failed"
    payments_collection.update_one({"order_id": order_id}, {"$set": {"status": status}})

    return create_response(200, "success", "Cập nhật trạng thái thanh toán")

@router.get("/payment-history")
def get_payment_history(user=Depends(get_current_user)):
    """Lấy lịch sử thanh toán của người dùng (**lỗi, đừng động vào**)"""
    history = list(payments_collection.find({"user_id": user["_id"]}, {"_id": 0}))
    return create_response(200, "success", "Lấy lịch sử thanh toán thành công", data=history)

@router.get("/return", response_class=HTMLResponse)
async def return_page(request: Request):
    """(**lỗi, đừng động vào**)"""
    params = request.query_params
    order_id = params.get("orderId")
    result_code = params.get("resultCode")

    if result_code == "0":
        status = "Thanh toán thành công!"
    else:
        status = "Thanh toán thất bại!"

    return f"""
    <html>
        <head><title>Kết quả Thanh Toán</title></head>
        <body>
            <h2>{status}</h2>
            <p>Mã đơn hàng: {order_id}</p>
        </body>
    </html>
    """
