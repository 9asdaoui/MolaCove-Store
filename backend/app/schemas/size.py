from typing import Optional
from pydantic import BaseModel, ConfigDict

class SizeBase(BaseModel):
    label: str
    display_order: int = 0

class SizeCreate(SizeBase):
    pass

class SizeUpdate(BaseModel):
    label: Optional[str] = None
    display_order: Optional[int] = None

class SizeRead(SizeBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
