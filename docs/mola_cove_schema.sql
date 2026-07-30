-- ==========================================================
-- MOLA COVE — DATABASE SCHEMA (PostgreSQL 15+)
-- Stack: FastAPI + PostgreSQL (backend) / Next.js (frontend) / Docker
-- ==========================================================

-- ---------- ENUM TYPES ----------
CREATE TYPE admin_role AS ENUM ('owner', 'staff');
CREATE TYPE stock_status AS ENUM ('in_stock', 'low_stock', 'out_of_stock');

-- ---------- updated_at TRIGGER HELPER ----------
CREATE OR REPLACE FUNCTION set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = now();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- ==========================================================
-- 1. ADMIN / AUTH — login only, no public signup route.
--    The one/few admin_users rows get created by a seed script or
--    a one-off CLI command, never through a public endpoint.
-- ==========================================================
CREATE TABLE admin_users (
  id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  email           VARCHAR(255) NOT NULL UNIQUE,
  password_hash   VARCHAR(255) NOT NULL,          -- bcrypt / argon2
  full_name       VARCHAR(150) NOT NULL,
  role            admin_role   NOT NULL DEFAULT 'owner',
  is_active       BOOLEAN      NOT NULL DEFAULT true,
  last_login_at   TIMESTAMPTZ,
  created_at      TIMESTAMPTZ  NOT NULL DEFAULT now(),
  updated_at      TIMESTAMPTZ  NOT NULL DEFAULT now()
);
CREATE TRIGGER trg_admin_users_updated_at
  BEFORE UPDATE ON admin_users
  FOR EACH ROW EXECUTE FUNCTION set_updated_at();

-- Lets you revoke a session (lost phone, staff offboarding) instead of
-- waiting for a JWT to expire on its own.
CREATE TABLE refresh_tokens (
  id            BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  admin_user_id BIGINT NOT NULL REFERENCES admin_users(id) ON DELETE CASCADE,
  token_hash    VARCHAR(255) NOT NULL UNIQUE,
  expires_at    TIMESTAMPTZ NOT NULL,
  revoked_at    TIMESTAMPTZ,
  created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_refresh_tokens_admin_user_id ON refresh_tokens(admin_user_id);

-- ==========================================================
-- 2. STORE SETTINGS — singleton row. Every "about the shop" fact
--    (WhatsApp number, Instagram, map location, delivery policy)
--    lives here so the owner can edit it from the dashboard —
--    never hardcoded in the frontend.
-- ==========================================================
CREATE TABLE store_settings (
  id                        SMALLINT PRIMARY KEY DEFAULT 1 CHECK (id = 1),
  store_name                VARCHAR(150) NOT NULL DEFAULT 'Mola Cove',
  tagline                   VARCHAR(255),                -- "More than just an outfit"
  description               TEXT,

  whatsapp_number           VARCHAR(20)  NOT NULL,       -- e.g. 2126XXXXXXXX
  whatsapp_message_template TEXT NOT NULL DEFAULT
    'Bonjour Mola Cove 🌙 Je suis intéressé(e) par : {product_name} – {price} DH. Merci !',

  instagram_handle          VARCHAR(100),
  instagram_url             VARCHAR(255),
  facebook_url              VARCHAR(255),
  tiktok_url                VARCHAR(255),

  address_text              VARCHAR(255),                -- "Salé, Maroc"
  city                      VARCHAR(100),
  latitude                  NUMERIC(9,6),
  longitude                 NUMERIC(9,6),
  google_maps_url           VARCHAR(500),

  delivery_policy_text      TEXT DEFAULT 'Livraison partout au Maroc',
  delivery_fee_default      NUMERIC(8,2) DEFAULT 0,
  free_delivery_threshold   NUMERIC(8,2),                -- NULL = no free-shipping tier
  currency_code             VARCHAR(3) NOT NULL DEFAULT 'MAD',

  logo_path                 VARCHAR(500),
  cover_path                VARCHAR(500),
  opening_hours             JSONB,                       -- {"mon":"9:00-19:00", ...}

  updated_at                TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TRIGGER trg_store_settings_updated_at
  BEFORE UPDATE ON store_settings
  FOR EACH ROW EXECUTE FUNCTION set_updated_at();

INSERT INTO store_settings (id, whatsapp_number) VALUES (1, '212600000000')
  ON CONFLICT (id) DO NOTHING;

-- ==========================================================
-- 3. CATEGORIES — self-referencing, so subcategories (e.g.
--    Kaftans > Kaftans mariage) work later without new tables.
-- ==========================================================
CREATE TABLE categories (
  id             BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  parent_id      BIGINT REFERENCES categories(id) ON DELETE SET NULL,
  name           VARCHAR(120) NOT NULL,
  slug           VARCHAR(140) NOT NULL UNIQUE,
  description    TEXT,
  image_path     VARCHAR(500),
  thumbnail_path VARCHAR(500),
  display_order  INTEGER NOT NULL DEFAULT 0,
  is_active      BOOLEAN NOT NULL DEFAULT true,
  created_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_categories_parent_id ON categories(parent_id);
CREATE INDEX idx_categories_is_active ON categories(is_active);
CREATE TRIGGER trg_categories_updated_at
  BEFORE UPDATE ON categories
  FOR EACH ROW EXECUTE FUNCTION set_updated_at();

-- ==========================================================
-- 4. TAGS — flexible cross-cutting labels ("Nouveauté", "Promo",
--    "Ramadan"), independent of the category tree. Mirrors the
--    brand's own Instagram Highlights (New Arrivals, Vibes...).
-- ==========================================================
CREATE TABLE tags (
  id            BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name          VARCHAR(80) NOT NULL UNIQUE,
  slug          VARCHAR(90) NOT NULL UNIQUE,
  display_order INTEGER NOT NULL DEFAULT 0,
  created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ==========================================================
-- 5. PRODUCTS
-- ==========================================================
CREATE TABLE products (
  id                BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  category_id       BIGINT REFERENCES categories(id) ON DELETE SET NULL,

  name              VARCHAR(200) NOT NULL,
  slug              VARCHAR(220) NOT NULL UNIQUE,
  description       TEXT,
  sku               VARCHAR(60) UNIQUE,

  price             NUMERIC(10,2) NOT NULL,
  compare_at_price  NUMERIC(10,2),                 -- shown crossed-out; NULL = no discount

  stock_status      stock_status NOT NULL DEFAULT 'in_stock',
  stock_quantity    INTEGER,                       -- NULL = owner doesn't track exact count

  is_featured       BOOLEAN NOT NULL DEFAULT false,
  is_active         BOOLEAN NOT NULL DEFAULT true,  -- visible in catalog vs draft/hidden
  display_order     INTEGER NOT NULL DEFAULT 0,

  view_count        INTEGER NOT NULL DEFAULT 0,     -- cheap popularity signal
  inquiry_count     INTEGER NOT NULL DEFAULT 0,     -- incremented on WhatsApp click

  deleted_at        TIMESTAMPTZ,                    -- soft delete = safe "trash", not gone forever
  created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at        TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_products_category_id ON products(category_id);
CREATE INDEX idx_products_is_active ON products(is_active) WHERE deleted_at IS NULL;
CREATE INDEX idx_products_is_featured ON products(is_featured) WHERE is_featured = true;
CREATE INDEX idx_products_deleted_at ON products(deleted_at);
CREATE TRIGGER trg_products_updated_at
  BEFORE UPDATE ON products
  FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TABLE product_tags (
  product_id BIGINT NOT NULL REFERENCES products(id) ON DELETE CASCADE,
  tag_id     BIGINT NOT NULL REFERENCES tags(id) ON DELETE CASCADE,
  PRIMARY KEY (product_id, tag_id)
);

-- ==========================================================
-- 6. PRODUCT IMAGES — multiple per product, 3 sizes each so the
--    catalog stays fast (thumbnail) without losing quality on the
--    detail page (medium) or admin zoom (original).
-- ==========================================================
CREATE TABLE product_images (
  id             BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  product_id     BIGINT NOT NULL REFERENCES products(id) ON DELETE CASCADE,

  original_path  VARCHAR(500) NOT NULL,   -- full quality — admin/zoom only
  medium_path    VARCHAR(500) NOT NULL,   -- ~800px webp — product detail page
  thumbnail_path VARCHAR(500) NOT NULL,   -- ~320px webp — catalog grid

  width          INTEGER,
  height         INTEGER,
  is_primary     BOOLEAN NOT NULL DEFAULT false,
  display_order  INTEGER NOT NULL DEFAULT 0,
  created_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_product_images_product_id ON product_images(product_id);
CREATE UNIQUE INDEX idx_product_images_one_primary
  ON product_images(product_id) WHERE is_primary = true;

-- ==========================================================
-- 7. SIZES & COLORS — global lookups (admin-manageable), so the
--    catalog can filter by size/color and renaming one value
--    (e.g. "Taille unique") updates it everywhere at once.
-- ==========================================================
CREATE TABLE sizes (
  id            BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  label         VARCHAR(20) NOT NULL UNIQUE,     -- "S", "M", "L", "Taille unique"
  display_order INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE colors (
  id            BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name          VARCHAR(50) NOT NULL UNIQUE,     -- "Bordeaux"
  hex_code      VARCHAR(7),                      -- "#6E1F2C" — optional swatch
  display_order INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE product_sizes (
  product_id BIGINT NOT NULL REFERENCES products(id) ON DELETE CASCADE,
  size_id    BIGINT NOT NULL REFERENCES sizes(id) ON DELETE CASCADE,
  PRIMARY KEY (product_id, size_id)
);

CREATE TABLE product_colors (
  product_id BIGINT NOT NULL REFERENCES products(id) ON DELETE CASCADE,
  color_id   BIGINT NOT NULL REFERENCES colors(id) ON DELETE CASCADE,
  PRIMARY KEY (product_id, color_id)
);

-- ==========================================================
-- 8. PRODUCT ATTRIBUTES — free-form key/value details (Matière,
--    Entretien, Occasion...). This is the answer to "idk exactly
--    what the owner will want to show": she can add any detail row
--    to any product from the dashboard, no schema change, ever.
-- ==========================================================
CREATE TABLE product_attributes (
  id            BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  product_id    BIGINT NOT NULL REFERENCES products(id) ON DELETE CASCADE,
  label         VARCHAR(80) NOT NULL,     -- "Matière", "Entretien", "Occasion"
  value         VARCHAR(255) NOT NULL,    -- "Soie", "Lavage à la main", "Soirée"
  display_order INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX idx_product_attributes_product_id ON product_attributes(product_id);

-- ==========================================================
-- 9. DELIVERY ZONES — optional per-city fee override. Today
--    delivery is nationwide flat-rate (store_settings.delivery_fee_default);
--    if this table is empty, the app just uses that default. If the
--    owner later wants "Salé/Rabat = 20 DH, rest of Morocco = 35 DH",
--    she adds rows here — no code change.
-- ==========================================================
CREATE TABLE delivery_zones (
  id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  city_name       VARCHAR(100) NOT NULL UNIQUE,
  fee             NUMERIC(8,2) NOT NULL,
  estimated_days  VARCHAR(20),            -- "1-2 jours"
  is_active       BOOLEAN NOT NULL DEFAULT true,
  display_order   INTEGER NOT NULL DEFAULT 0
);

-- ==========================================================
-- 10. PRODUCT INQUIRIES — one row per "Commander sur WhatsApp" tap.
--     No order/payment system needed since the actual sale happens
--     in the WhatsApp chat — this just gives the owner a "what do
--     people actually want" view in the dashboard.
-- ==========================================================
CREATE TABLE product_inquiries (
  id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  product_id  BIGINT NOT NULL REFERENCES products(id) ON DELETE CASCADE,
  created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_product_inquiries_product_id ON product_inquiries(product_id);
CREATE INDEX idx_product_inquiries_created_at ON product_inquiries(created_at);
