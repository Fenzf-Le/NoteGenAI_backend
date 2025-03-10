from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class PaymentRequest(BaseModel):
    amount: int
    note: str
    bank_account: str  # Số tài khoản nhận tiền
    bank_id: str       # Mã ngân hàng nhận tiền (VD: 970422 cho Vietcombank)

class PaymentHistory(BaseModel):
    user_id: str
    amount: int
    note: str
    bank_account: str
    bank_id: str
    qr_code: str
    status: str = "pending"  # pending | completed | failed
    created_at: datetime = datetime.utcnow()
    completed_at: Optional[datetime] = None
