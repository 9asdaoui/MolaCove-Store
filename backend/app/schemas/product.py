"""
product.py — Pydantic schemas for products.

- ProductCreate  : requires name, price, category_id (API-level enforcement)
- ProductUpdate  : all fields optional for PATCH semantics
- ProductListItem: thin model for catalog grid — only primary thumbnail, no nested relations
- ProductDetail  : full nested model for product page
"""
from typing import Optional, List
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from app.schemas.product_image import ProductImageRead
from app.schemas.product_attribute import ProductAttributeRead


# ─── Nested sub-objects ─────────────────────────────────────────────────────

class CategoryNested(BaseModel):
    id: int
    name: str
    slug: str
    model_config = ConfigDict(from_attributes=True)


class TagNested(BaseModel):
    id: int
    name: str
    slug: str
    model_config = ConfigDict(from_attributes=True)


class SizeNested(BaseModel):
    id: int
    label: str
    model_config = ConfigDict(from_attributes=True)


class ColorNested(BaseModel):
    id: int
    name: str
    hex_code: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)


# ─── Core schemas ────────────────────────────────────────────────────────────

class ProductCreate(BaseModel):
    """Requires name, price, and category_id at the API level (business rule)."""
    name: str
    price: Decimal
    category_id: int  # required at API level even though DB is nullable
    sku: Optional[str] = None
    description: Optional[str] = None
    compare_at_price: Optional[Decimal] = None
    stock_status: str = "in_stock"
    stock_quantity: Optional[int] = None
    is_featured: bool = False
    is_active: bool = True
    display_order: int = 0


class ProductUpdate(BaseModel):
    """All fields optional — PATCH semantics."""
    name: Optional[str] = None
    price: Optional[Decimal] = None
    category_id: Optional[int] = None
    sku: Optional[str] = None
    description: Optional[str] = None
    compare_at_price: Optional[Decimal] = None
    stock_status: Optional[str] = None
    stock_quantity: Optional[int] = None
    is_featured: Optional[bool] = None
    is_active: Optional[bool] = None
    display_order: Optional[int] = None


class ProductListItem(BaseModel):
    """
    Deliberately thin: only what the catalog grid needs.
    No nested lists — avoids N+1 issues on large catalogs.
    """
    id: int
    name: str
    slug: str
    price: Decimal
    compare_at_price: Optional[Decimal] = None
    stock_status: str
    # Resolved from the primary image in Python, not a relation load
    primary_image_thumbnail: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class ProductDetail(BaseModel):
    """Full nested model for the product detail page."""
    id: int
    name: str
    slug: str
    sku: Optional[str] = None
    description: Optional[str] = None
    price: Decimal
    compare_at_price: Optional[Decimal] = None
    stock_status: str
    stock_quantity: Optional[int] = None
    is_featured: bool
    is_active: bool
    display_order: int
    view_count: int
    inquiry_count: int
    deleted_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    category: Optional[CategoryNested] = None
    images: List[ProductImageRead] = []
    sizes: List[SizeNested] = []
    colors: List[ColorNested] = []
    tags: List[TagNested] = []
    attributes: List[ProductAttributeRead] = []

    model_config = ConfigDict(from_attributes=True)


# ─── Bulk-reorder payload ────────────────────────────────────────────────────

class ProductReorderItem(BaseModel):
    id: int
    display_order: int


# ─── M2M sync payloads ───────────────────────────────────────────────────────

class IDListPayload(BaseModel):
    """Generic payload for PUT /sizes, /colors, /tags — list of ids."""
    ids: List[int]


# ─── Inquiry response ────────────────────────────────────────────────────────

class InquiryResponse(BaseModel):
    product_id: int
    inquiry_count: int
