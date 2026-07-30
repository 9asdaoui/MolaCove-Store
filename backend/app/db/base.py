"""
base.py — SQLAlchemy declarative base.

All models are imported here so Alembic autogenerate can discover every table.
Import order matters for FK resolution: admin → store → catalog.
"""

from sqlalchemy.orm import DeclarativeBase


from app.db.base_class import Base


# ── Model imports (keep in dependency order) ──────────────────────────────────
from app.db.models.admin import AdminUser, RefreshToken          # noqa: F401, E402
from app.db.models.store import StoreSetting                     # noqa: F401, E402
from app.db.models.catalog import (                              # noqa: F401, E402
    Category,
    Tag,
    Product,
    ProductTag,
    ProductImage,
    Size,
    Color,
    ProductSize,
    ProductColor,
    ProductAttribute,
    DeliveryZone,
    ProductInquiry,
)
