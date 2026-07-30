"""
product_attribute.py — Pydantic schemas for product_attributes.
"""
from pydantic import BaseModel, ConfigDict


class ProductAttributeBase(BaseModel):
    label: str
    value: str
    display_order: int = 0


class ProductAttributeCreate(ProductAttributeBase):
    pass


class ProductAttributeUpdate(BaseModel):
    label: str | None = None
    value: str | None = None
    display_order: int | None = None


class ProductAttributeRead(ProductAttributeBase):
    id: int
    product_id: int

    model_config = ConfigDict(from_attributes=True)
