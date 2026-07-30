"""
catalog.py — categories, tags, products, product_tags, product_images,
             sizes, colors, product_sizes, product_colors,
             product_attributes, delivery_zones, product_inquiries

Mirrors mola_cove_schema.sql §§3-10 exactly.
"""

import enum
from datetime import datetime
from typing import Optional, List

from sqlalchemy import (
    BigInteger,
    Boolean,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    Enum as SAEnum,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base


# ─── Enum ────────────────────────────────────────────────────────────────────

class StockStatus(str, enum.Enum):
    in_stock = "in_stock"
    low_stock = "low_stock"
    out_of_stock = "out_of_stock"


# ─── 3. categories ───────────────────────────────────────────────────────────

class Category(Base):
    __tablename__ = "categories"

    __table_args__ = (
        Index("idx_categories_parent_id", "parent_id"),
        Index("idx_categories_is_active", "is_active"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    parent_id: Mapped[Optional[int]] = mapped_column(
        BigInteger,
        ForeignKey("categories.id", ondelete="SET NULL"),
        nullable=True,
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    slug: Mapped[str] = mapped_column(String(140), nullable=False, unique=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    image_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    thumbnail_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default="true")
    created_at: Mapped[datetime] = mapped_column(nullable=False, server_default="now()")
    updated_at: Mapped[datetime] = mapped_column(nullable=False, server_default="now()")

    # self-referential relationship
    children: Mapped[List["Category"]] = relationship(back_populates="parent")
    parent: Mapped[Optional["Category"]] = relationship(back_populates="children", remote_side="Category.id")

    products: Mapped[List["Product"]] = relationship(back_populates="category")


# ─── 4. tags ─────────────────────────────────────────────────────────────────

class Tag(Base):
    __tablename__ = "tags"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(80), nullable=False, unique=True)
    slug: Mapped[str] = mapped_column(String(90), nullable=False, unique=True)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    created_at: Mapped[datetime] = mapped_column(nullable=False, server_default="now()")

    # M2M via product_tags
    products: Mapped[List["Product"]] = relationship(
        secondary="product_tags", back_populates="tags"
    )


# ─── 5. products ─────────────────────────────────────────────────────────────

class Product(Base):
    __tablename__ = "products"

    __table_args__ = (
        Index("idx_products_category_id", "category_id"),
        # partial indexes — must use postgresql_where
        Index(
            "idx_products_is_active",
            "is_active",
            postgresql_where=text("deleted_at IS NULL"),
        ),
        Index(
            "idx_products_is_featured",
            "is_featured",
            postgresql_where=text("is_featured = true"),
        ),
        Index("idx_products_deleted_at", "deleted_at"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    category_id: Mapped[Optional[int]] = mapped_column(
        BigInteger,
        ForeignKey("categories.id", ondelete="SET NULL"),
        nullable=True,
    )

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    slug: Mapped[str] = mapped_column(String(220), nullable=False, unique=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    sku: Mapped[Optional[str]] = mapped_column(String(60), nullable=True, unique=True)

    price: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    compare_at_price: Mapped[Optional[float]] = mapped_column(Numeric(10, 2), nullable=True)

    stock_status: Mapped[StockStatus] = mapped_column(
        SAEnum(StockStatus, name="stock_status", create_type=False),
        nullable=False,
        default=StockStatus.in_stock,
        server_default="in_stock",
    )
    stock_quantity: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    is_featured: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="false")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default="true")
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")

    view_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    inquiry_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")

    deleted_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    created_at: Mapped[datetime] = mapped_column(nullable=False, server_default="now()")
    updated_at: Mapped[datetime] = mapped_column(nullable=False, server_default="now()")

    # relationships
    category: Mapped[Optional["Category"]] = relationship(back_populates="products")
    tags: Mapped[List["Tag"]] = relationship(
        secondary="product_tags", back_populates="products"
    )
    images: Mapped[List["ProductImage"]] = relationship(
        back_populates="product", cascade="all, delete-orphan"
    )
    sizes: Mapped[List["Size"]] = relationship(
        secondary="product_sizes", back_populates="products"
    )
    colors: Mapped[List["Color"]] = relationship(
        secondary="product_colors", back_populates="products"
    )
    attributes: Mapped[List["ProductAttribute"]] = relationship(
        back_populates="product", cascade="all, delete-orphan"
    )
    inquiries: Mapped[List["ProductInquiry"]] = relationship(
        back_populates="product", cascade="all, delete-orphan"
    )


# ─── 5b. product_tags (M2M association table) ────────────────────────────────

class ProductTag(Base):
    __tablename__ = "product_tags"

    product_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("products.id", ondelete="CASCADE"),
        primary_key=True,
    )
    tag_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("tags.id", ondelete="CASCADE"),
        primary_key=True,
    )


# ─── 6. product_images ───────────────────────────────────────────────────────

class ProductImage(Base):
    __tablename__ = "product_images"

    __table_args__ = (
        Index("idx_product_images_product_id", "product_id"),
        # partial unique index — only one primary image per product
        Index(
            "idx_product_images_one_primary",
            "product_id",
            unique=True,
            postgresql_where=text("is_primary = true"),
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("products.id", ondelete="CASCADE"),
        nullable=False,
    )

    original_path: Mapped[str] = mapped_column(String(500), nullable=False)
    medium_path: Mapped[str] = mapped_column(String(500), nullable=False)
    thumbnail_path: Mapped[str] = mapped_column(String(500), nullable=False)

    width: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    height: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    is_primary: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="false")
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    created_at: Mapped[datetime] = mapped_column(nullable=False, server_default="now()")

    product: Mapped["Product"] = relationship(back_populates="images")


# ─── 7. sizes ────────────────────────────────────────────────────────────────

class Size(Base):
    __tablename__ = "sizes"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    label: Mapped[str] = mapped_column(String(20), nullable=False, unique=True)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")

    products: Mapped[List["Product"]] = relationship(
        secondary="product_sizes", back_populates="sizes"
    )


class Color(Base):
    __tablename__ = "colors"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    hex_code: Mapped[Optional[str]] = mapped_column(String(7), nullable=True)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")

    products: Mapped[List["Product"]] = relationship(
        secondary="product_colors", back_populates="colors"
    )


# ─── 7b. product_sizes & product_colors (M2M) ────────────────────────────────

class ProductSize(Base):
    __tablename__ = "product_sizes"

    product_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("products.id", ondelete="CASCADE"),
        primary_key=True,
    )
    size_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("sizes.id", ondelete="CASCADE"),
        primary_key=True,
    )


class ProductColor(Base):
    __tablename__ = "product_colors"

    product_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("products.id", ondelete="CASCADE"),
        primary_key=True,
    )
    color_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("colors.id", ondelete="CASCADE"),
        primary_key=True,
    )


# ─── 8. product_attributes ───────────────────────────────────────────────────

class ProductAttribute(Base):
    __tablename__ = "product_attributes"

    __table_args__ = (
        Index("idx_product_attributes_product_id", "product_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("products.id", ondelete="CASCADE"),
        nullable=False,
    )
    label: Mapped[str] = mapped_column(String(80), nullable=False)
    value: Mapped[str] = mapped_column(String(255), nullable=False)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")

    product: Mapped["Product"] = relationship(back_populates="attributes")


# ─── 9. delivery_zones ───────────────────────────────────────────────────────

class DeliveryZone(Base):
    __tablename__ = "delivery_zones"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    city_name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    fee: Mapped[float] = mapped_column(Numeric(8, 2), nullable=False)
    estimated_days: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default="true")
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")


# ─── 10. product_inquiries ───────────────────────────────────────────────────

class ProductInquiry(Base):
    __tablename__ = "product_inquiries"

    __table_args__ = (
        Index("idx_product_inquiries_product_id", "product_id"),
        Index("idx_product_inquiries_created_at", "created_at"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("products.id", ondelete="CASCADE"),
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(nullable=False, server_default="now()")

    product: Mapped["Product"] = relationship(back_populates="inquiries")
