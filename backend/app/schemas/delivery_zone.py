from typing import Optional
from decimal import Decimal
from pydantic import BaseModel, ConfigDict

class DeliveryZoneBase(BaseModel):
    city_name: str
    fee: Decimal
    estimated_days: Optional[str] = None
    is_active: bool = True
    display_order: int = 0

class DeliveryZoneCreate(DeliveryZoneBase):
    pass

class DeliveryZoneUpdate(BaseModel):
    city_name: Optional[str] = None
    fee: Optional[Decimal] = None
    estimated_days: Optional[str] = None
    is_active: Optional[bool] = None
    display_order: Optional[int] = None

class DeliveryZoneRead(DeliveryZoneBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
