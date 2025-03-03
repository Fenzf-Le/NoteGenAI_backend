# models/item_model.py
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class Item(BaseModel):
    user_id: str
    folder_id: Optional[str] = None
    name: str
    content: str
    type: str  # "original", "summary", "note"
    created_at: Optional[datetime] = datetime.utcnow()
    updated_at: Optional[datetime] = None
    is_deleted: bool = False  # Đánh dấu file có bị xóa không
