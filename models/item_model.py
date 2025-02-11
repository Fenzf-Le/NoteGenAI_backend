from pydantic import BaseModel, EmailStr
from typing import Optional

class Item(BaseModel):
    user_id: int
    folder_id: Optional[int] = None
    name: str
    content: str
    type: str
    created_at: Optional[str] = None