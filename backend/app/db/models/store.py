"""
store.py — store_settings
Mirrors mola_cove_schema.sql §2 exactly.

Singleton pattern: id SMALLINT PRIMARY KEY DEFAULT 1 CHECK (id = 1).
"""

from datetime import datetime
from typing import Optional

from sqlalchemy import (
    CheckConstraint,
    Numeric,
    SmallInteger,
    String,
    Text,
    JSON,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base_class import Base


class StoreSetting(Base):
    __tablename__ = "store_settings"

    __table_args__ = (
        CheckConstraint("id = 1", name="store_settings_singleton"),
    )

    id: Mapped[int] = mapped_column(SmallInteger, primary_key=True, default=1, server_default="1")

    store_name: Mapped[str] = mapped_column(String(150), nullable=False, default="Mola Cove", server_default="Mola Cove")
    tagline: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    whatsapp_number: Mapped[str] = mapped_column(String(20), nullable=False)
    whatsapp_message_template: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default="Bonjour Mola Cove 🌙 Je suis intéressé(e) par : {product_name} – {price} DH. Merci !",
        server_default="Bonjour Mola Cove 🌙 Je suis intéressé(e) par : {product_name} – {price} DH. Merci !",
    )

    instagram_handle: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    instagram_url: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    facebook_url: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    tiktok_url: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    address_text: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    city: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    latitude: Mapped[Optional[float]] = mapped_column(Numeric(9, 6), nullable=True)
    longitude: Mapped[Optional[float]] = mapped_column(Numeric(9, 6), nullable=True)
    google_maps_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    delivery_policy_text: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        default="Livraison partout au Maroc",
        server_default="Livraison partout au Maroc",
    )
    delivery_fee_default: Mapped[Optional[float]] = mapped_column(Numeric(8, 2), nullable=True, default=0, server_default="0")
    free_delivery_threshold: Mapped[Optional[float]] = mapped_column(Numeric(8, 2), nullable=True)
    currency_code: Mapped[str] = mapped_column(String(3), nullable=False, default="MAD", server_default="MAD")

    logo_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    cover_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    opening_hours: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    updated_at: Mapped[datetime] = mapped_column(nullable=False, server_default="now()")
