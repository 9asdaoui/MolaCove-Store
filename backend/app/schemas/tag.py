from typing import Optional
from datetime import datetime
from pydantic import BaseModel, ConfigDict

class TagBase(BaseModel):
    name: str
    display_order: int = 0

class TagCreate(TagBase):
    pass

class TagUpdate(BaseModel):
    name: Optional[str] = None
    display_order: Optional[int] = None

class TagRead(TagBase):
    id: int
    slug: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
