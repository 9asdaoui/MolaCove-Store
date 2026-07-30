from typing import Optional
from pydantic import BaseModel, ConfigDict, Field

class ColorBase(BaseModel):
    name: str
    hex_code: Optional[str] = Field(None, pattern=r"^#([A-Fa-f0-9]{6}|[A-Fa-f0-9]{3})$")
    display_order: int = 0

class ColorCreate(ColorBase):
    pass

class ColorUpdate(BaseModel):
    name: Optional[str] = None
    hex_code: Optional[str] = Field(None, pattern=r"^#([A-Fa-f0-9]{6}|[A-Fa-f0-9]{3})$")
    display_order: Optional[int] = None

class ColorRead(ColorBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
