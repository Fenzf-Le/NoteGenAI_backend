# models/trash_bin_model.py
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class TrashBin(BaseModel):
    user_id: str
    folder_id: Optional[str] = None
    item_id: Optional[str] = None
    deleted_at: Optional[datetime] = datetime.utcnow()
