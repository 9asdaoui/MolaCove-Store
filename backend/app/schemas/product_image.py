"""
product_image.py — Pydantic schemas for product_images.
"""
from typing import Optional
from datetime import datetime
from pydantic import BaseModel, ConfigDict


class ProductImageBase(BaseModel):
    display_order: int = 0
    is_primary: bool = False


class ProductImageCreate(ProductImageBase):
    product_id: int
    original_path: str
    medium_path: str
    thumbnail_path: str
    width: Optional[int] = None
    height: Optional[int] = None


class ProductImageUpdate(BaseModel):
    is_primary: Optional[bool] = None
    display_order: Optional[int] = None


class ProductImageRead(ProductImageBase):
    id: int
    product_id: int
    original_path: str
    medium_path: str
    thumbnail_path: str
    width: Optional[int] = None
    height: Optional[int] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
