from pydantic import BaseModel
from typing import Optional

class MessageCreate(BaseModel):
    text: str
    lat: float
    lng: float
    color: str
    parent_id: Optional[int] = None