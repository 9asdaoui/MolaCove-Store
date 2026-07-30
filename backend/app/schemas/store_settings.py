from typing import Optional, Dict, Any
from decimal import Decimal
from datetime import datetime
from pydantic import BaseModel, ConfigDict

class StoreSettingsBase(BaseModel):
    store_name: str
    tagline: Optional[str] = None
    description: Optional[str] = None
    whatsapp_number: str
    whatsapp_message_template: str
    instagram_handle: Optional[str] = None
    instagram_url: Optional[str] = None
    facebook_url: Optional[str] = None
    tiktok_url: Optional[str] = None
    address_text: Optional[str] = None
    city: Optional[str] = None
    latitude: Optional[Decimal] = None
    longitude: Optional[Decimal] = None
    google_maps_url: Optional[str] = None
    delivery_policy_text: Optional[str] = None
    delivery_fee_default: Optional[Decimal] = None
    free_delivery_threshold: Optional[Decimal] = None
    currency_code: str
    opening_hours: Optional[Dict[str, Any]] = None

class StoreSettingsUpdate(BaseModel):
    store_name: Optional[str] = None
    tagline: Optional[str] = None
    description: Optional[str] = None
    whatsapp_number: Optional[str] = None
    whatsapp_message_template: Optional[str] = None
    instagram_handle: Optional[str] = None
    instagram_url: Optional[str] = None
    facebook_url: Optional[str] = None
    tiktok_url: Optional[str] = None
    address_text: Optional[str] = None
    city: Optional[str] = None
    latitude: Optional[Decimal] = None
    longitude: Optional[Decimal] = None
    google_maps_url: Optional[str] = None
    delivery_policy_text: Optional[str] = None
    delivery_fee_default: Optional[Decimal] = None
    free_delivery_threshold: Optional[Decimal] = None
    currency_code: Optional[str] = None
    opening_hours: Optional[Dict[str, Any]] = None

class StoreSettingsRead(StoreSettingsBase):
    id: int = 1
    logo_path: Optional[str] = None
    cover_path: Optional[str] = None
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
