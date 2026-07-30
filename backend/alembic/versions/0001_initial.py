"""Initial schema — all Mola Cove tables

Revision ID: 0001_initial
Revises:
Create Date: 2026-07-25

Implements mola_cove_schema.sql exactly:
  - ENUM types: admin_role, stock_status
  - Tables §1-10 with all indexes and the singleton CHECK constraint
  - Partial indexes (postgresql_where) written by hand because
    Alembic autogenerate does not emit them reliably.
  - The updated_at TRIGGER cannot be expressed in Alembic DDL —
    it is run as raw SQL in upgrade() / dropped in downgrade().
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers
revision: str = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # ── ENUM TYPES ──────────────────────────────────────────────────────────
    admin_role_enum = postgresql.ENUM(
        "owner", "staff", name="admin_role", create_type=True
    )
    stock_status_enum = postgresql.ENUM(
        "in_stock", "low_stock", "out_of_stock", name="stock_status", create_type=True
    )
    admin_role_enum.create(op.get_bind(), checkfirst=True)
    stock_status_enum.create(op.get_bind(), checkfirst=True)

    # ── updated_at TRIGGER FUNCTION ─────────────────────────────────────────
    op.execute("""
        CREATE OR REPLACE FUNCTION set_updated_at()
        RETURNS TRIGGER AS $$
        BEGIN
          NEW.updated_at = now();
          RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
    """)

    # ── §1 admin_users ───────────────────────────────────────────────────────
    op.create_table(
        "admin_users",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), primary_key=True),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("full_name", sa.String(150), nullable=False),
        sa.Column(
            "role",
            postgresql.ENUM("owner", "staff", name="admin_role", create_type=False),
            nullable=False,
            server_default="owner",
        ),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("last_login_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            sa.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.UniqueConstraint("email", name="uq_admin_users_email"),
    )
    op.execute("""
        CREATE TRIGGER trg_admin_users_updated_at
          BEFORE UPDATE ON admin_users
          FOR EACH ROW EXECUTE FUNCTION set_updated_at();
    """)

    # ── §1 refresh_tokens ────────────────────────────────────────────────────
    op.create_table(
        "refresh_tokens",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), primary_key=True),
        sa.Column(
            "admin_user_id",
            sa.BigInteger(),
            sa.ForeignKey("admin_users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("token_hash", sa.String(255), nullable=False),
        sa.Column("expires_at", sa.TIMESTAMP(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.UniqueConstraint("token_hash", name="uq_refresh_tokens_token_hash"),
    )
    op.create_index(
        "idx_refresh_tokens_admin_user_id", "refresh_tokens", ["admin_user_id"]
    )

    # ── §2 store_settings (singleton) ────────────────────────────────────────
    op.create_table(
        "store_settings",
        sa.Column(
            "id",
            sa.SmallInteger(),
            primary_key=True,
            server_default="1",
        ),
        sa.Column(
            "store_name",
            sa.String(150),
            nullable=False,
            server_default="Mola Cove",
        ),
        sa.Column("tagline", sa.String(255), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("whatsapp_number", sa.String(20), nullable=False),
        sa.Column(
            "whatsapp_message_template",
            sa.Text(),
            nullable=False,
            server_default=(
                "Bonjour Mola Cove 🌙 Je suis intéressé(e) par : "
                "{product_name} – {price} DH. Merci !"
            ),
        ),
        sa.Column("instagram_handle", sa.String(100), nullable=True),
        sa.Column("instagram_url", sa.String(255), nullable=True),
        sa.Column("facebook_url", sa.String(255), nullable=True),
        sa.Column("tiktok_url", sa.String(255), nullable=True),
        sa.Column("address_text", sa.String(255), nullable=True),
        sa.Column("city", sa.String(100), nullable=True),
        sa.Column("latitude", sa.Numeric(9, 6), nullable=True),
        sa.Column("longitude", sa.Numeric(9, 6), nullable=True),
        sa.Column("google_maps_url", sa.String(500), nullable=True),
        sa.Column(
            "delivery_policy_text",
            sa.Text(),
            nullable=True,
            server_default="Livraison partout au Maroc",
        ),
        sa.Column(
            "delivery_fee_default",
            sa.Numeric(8, 2),
            nullable=True,
            server_default="0",
        ),
        sa.Column("free_delivery_threshold", sa.Numeric(8, 2), nullable=True),
        sa.Column(
            "currency_code",
            sa.String(3),
            nullable=False,
            server_default="MAD",
        ),
        sa.Column("logo_path", sa.String(500), nullable=True),
        sa.Column("cover_path", sa.String(500), nullable=True),
        sa.Column("opening_hours", postgresql.JSONB(), nullable=True),
        sa.Column(
            "updated_at",
            sa.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.CheckConstraint("id = 1", name="store_settings_singleton"),
    )
    op.execute("""
        CREATE TRIGGER trg_store_settings_updated_at
          BEFORE UPDATE ON store_settings
          FOR EACH ROW EXECUTE FUNCTION set_updated_at();
    """)
    # Seed the singleton row
    op.execute(
        "INSERT INTO store_settings (id, whatsapp_number) VALUES (1, '212600000000') "
        "ON CONFLICT (id) DO NOTHING;"
    )

    # ── §3 categories ────────────────────────────────────────────────────────
    op.create_table(
        "categories",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), primary_key=True),
        sa.Column(
            "parent_id",
            sa.BigInteger(),
            sa.ForeignKey("categories.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("slug", sa.String(140), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("image_path", sa.String(500), nullable=True),
        sa.Column("thumbnail_path", sa.String(500), nullable=True),
        sa.Column("display_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            sa.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.UniqueConstraint("slug", name="uq_categories_slug"),
    )
    op.create_index("idx_categories_parent_id", "categories", ["parent_id"])
    op.create_index("idx_categories_is_active", "categories", ["is_active"])
    op.execute("""
        CREATE TRIGGER trg_categories_updated_at
          BEFORE UPDATE ON categories
          FOR EACH ROW EXECUTE FUNCTION set_updated_at();
    """)

    # ── §4 tags ──────────────────────────────────────────────────────────────
    op.create_table(
        "tags",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), primary_key=True),
        sa.Column("name", sa.String(80), nullable=False),
        sa.Column("slug", sa.String(90), nullable=False),
        sa.Column("display_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.UniqueConstraint("name", name="uq_tags_name"),
        sa.UniqueConstraint("slug", name="uq_tags_slug"),
    )

    # ── §5 products ──────────────────────────────────────────────────────────
    op.create_table(
        "products",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), primary_key=True),
        sa.Column(
            "category_id",
            sa.BigInteger(),
            sa.ForeignKey("categories.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("slug", sa.String(220), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("sku", sa.String(60), nullable=True),
        sa.Column("price", sa.Numeric(10, 2), nullable=False),
        sa.Column("compare_at_price", sa.Numeric(10, 2), nullable=True),
        sa.Column(
            "stock_status",
            postgresql.ENUM(
                "in_stock", "low_stock", "out_of_stock",
                name="stock_status",
                create_type=False,
            ),
            nullable=False,
            server_default="in_stock",
        ),
        sa.Column("stock_quantity", sa.Integer(), nullable=True),
        sa.Column("is_featured", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("display_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("view_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("inquiry_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("deleted_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            sa.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.UniqueConstraint("slug", name="uq_products_slug"),
        sa.UniqueConstraint("sku", name="uq_products_sku"),
    )
    op.create_index("idx_products_category_id", "products", ["category_id"])
    op.create_index(
        "idx_products_is_active",
        "products",
        ["is_active"],
        postgresql_where=sa.text("deleted_at IS NULL"),
    )
    op.create_index(
        "idx_products_is_featured",
        "products",
        ["is_featured"],
        postgresql_where=sa.text("is_featured = true"),
    )
    op.create_index("idx_products_deleted_at", "products", ["deleted_at"])
    op.execute("""
        CREATE TRIGGER trg_products_updated_at
          BEFORE UPDATE ON products
          FOR EACH ROW EXECUTE FUNCTION set_updated_at();
    """)

    # ── §5b product_tags ─────────────────────────────────────────────────────
    op.create_table(
        "product_tags",
        sa.Column(
            "product_id",
            sa.BigInteger(),
            sa.ForeignKey("products.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column(
            "tag_id",
            sa.BigInteger(),
            sa.ForeignKey("tags.id", ondelete="CASCADE"),
            primary_key=True,
        ),
    )

    # ── §6 product_images ────────────────────────────────────────────────────
    op.create_table(
        "product_images",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), primary_key=True),
        sa.Column(
            "product_id",
            sa.BigInteger(),
            sa.ForeignKey("products.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("original_path", sa.String(500), nullable=False),
        sa.Column("medium_path", sa.String(500), nullable=False),
        sa.Column("thumbnail_path", sa.String(500), nullable=False),
        sa.Column("width", sa.Integer(), nullable=True),
        sa.Column("height", sa.Integer(), nullable=True),
        sa.Column("is_primary", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("display_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
    )
    op.create_index("idx_product_images_product_id", "product_images", ["product_id"])
    # PARTIAL UNIQUE INDEX — only one primary image allowed per product
    op.create_index(
        "idx_product_images_one_primary",
        "product_images",
        ["product_id"],
        unique=True,
        postgresql_where=sa.text("is_primary = true"),
    )

    # ── §7 sizes ─────────────────────────────────────────────────────────────
    op.create_table(
        "sizes",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), primary_key=True),
        sa.Column("label", sa.String(20), nullable=False),
        sa.Column("display_order", sa.Integer(), nullable=False, server_default="0"),
        sa.UniqueConstraint("label", name="uq_sizes_label"),
    )

    # ── §7 colors ────────────────────────────────────────────────────────────
    op.create_table(
        "colors",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), primary_key=True),
        sa.Column("name", sa.String(50), nullable=False),
        sa.Column("hex_code", sa.String(7), nullable=True),
        sa.Column("display_order", sa.Integer(), nullable=False, server_default="0"),
        sa.UniqueConstraint("name", name="uq_colors_name"),
    )

    # ── §7b product_sizes ────────────────────────────────────────────────────
    op.create_table(
        "product_sizes",
        sa.Column(
            "product_id",
            sa.BigInteger(),
            sa.ForeignKey("products.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column(
            "size_id",
            sa.BigInteger(),
            sa.ForeignKey("sizes.id", ondelete="CASCADE"),
            primary_key=True,
        ),
    )

    # ── §7b product_colors ───────────────────────────────────────────────────
    op.create_table(
        "product_colors",
        sa.Column(
            "product_id",
            sa.BigInteger(),
            sa.ForeignKey("products.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column(
            "color_id",
            sa.BigInteger(),
            sa.ForeignKey("colors.id", ondelete="CASCADE"),
            primary_key=True,
        ),
    )

    # ── §8 product_attributes ────────────────────────────────────────────────
    op.create_table(
        "product_attributes",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), primary_key=True),
        sa.Column(
            "product_id",
            sa.BigInteger(),
            sa.ForeignKey("products.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("label", sa.String(80), nullable=False),
        sa.Column("value", sa.String(255), nullable=False),
        sa.Column("display_order", sa.Integer(), nullable=False, server_default="0"),
    )
    op.create_index(
        "idx_product_attributes_product_id", "product_attributes", ["product_id"]
    )

    # ── §9 delivery_zones ────────────────────────────────────────────────────
    op.create_table(
        "delivery_zones",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), primary_key=True),
        sa.Column("city_name", sa.String(100), nullable=False),
        sa.Column("fee", sa.Numeric(8, 2), nullable=False),
        sa.Column("estimated_days", sa.String(20), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("display_order", sa.Integer(), nullable=False, server_default="0"),
        sa.UniqueConstraint("city_name", name="uq_delivery_zones_city_name"),
    )

    # ── §10 product_inquiries ────────────────────────────────────────────────
    op.create_table(
        "product_inquiries",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), primary_key=True),
        sa.Column(
            "product_id",
            sa.BigInteger(),
            sa.ForeignKey("products.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
    )
    op.create_index(
        "idx_product_inquiries_product_id", "product_inquiries", ["product_id"]
    )
    op.create_index(
        "idx_product_inquiries_created_at", "product_inquiries", ["created_at"]
    )


def downgrade() -> None:
    # Drop in reverse dependency order
    op.drop_table("product_inquiries")
    op.drop_table("delivery_zones")
    op.drop_table("product_attributes")
    op.drop_table("product_colors")
    op.drop_table("product_sizes")
    op.drop_table("colors")
    op.drop_table("sizes")
    op.drop_table("product_images")
    op.drop_table("product_tags")
    op.drop_table("products")
    op.drop_table("tags")
    op.drop_table("categories")
    op.drop_table("store_settings")
    op.drop_table("refresh_tokens")
    op.drop_table("admin_users")

    # Drop trigger function
    op.execute("DROP FUNCTION IF EXISTS set_updated_at() CASCADE;")

    # Drop enum types
    op.execute("DROP TYPE IF EXISTS stock_status;")
    op.execute("DROP TYPE IF EXISTS admin_role;")
