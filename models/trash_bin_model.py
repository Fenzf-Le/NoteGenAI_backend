from pydantic import BaseModel, EmailStr
from typing import Optional

class TrashBin(BaseModel):
    user_id: int
    folder_id: Optional[int] = None
    item_id: Optional[int] = None
    deleted_at: Optional[str] = None