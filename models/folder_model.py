# models/folder_model.py
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class Folder(BaseModel):
    user_id: str
    name: str
    parent_id: Optional[str] = None
    created_at: Optional[datetime] = datetime.utcnow()
    updated_at: Optional[datetime] = None
    is_deleted: bool = False  # Đánh dấu folder có bị xóa không
