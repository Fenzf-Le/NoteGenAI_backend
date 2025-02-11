from pydantic import BaseModel, EmailStr
from typing import Optional

class Folder(BaseModel):
    user_id: int
    name: str
    parent_id: Optional[int] = None
    created_at: Optional[str] = None