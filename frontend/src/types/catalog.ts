export type StockStatus = "in_stock" | "low_stock" | "out_of_stock";

/** Pydantic Decimal fields serialize as JSON strings. */
export type Money = string | number;

export interface CategoryRead {
  id: number;
  slug: string;
  name: string;
  description?: string | null;
  display_order: number;
  is_active: boolean;
  image_path?: string | null;
  thumbnail_path?: string | null;
  parent_id?: number | null;
  created_at: string;
  updated_at: string;
}

export interface ProductImageRead {
  id: number;
  product_id: number;
  display_order: number;
  is_primary: boolean;
  original_path: string;
  medium_path: string;
  thumbnail_path: string;
  width?: number | null;
  height?: number | null;
  created_at: string;
}

export interface ProductAttributeRead {
  id: number;
  product_id: number;
  label: string;
  value: string;
  display_order: number;
}

export interface SizeNested {
  id: number;
  label: string;
}

export interface ColorNested {
  id: number;
  name: string;
  hex_code?: string | null;
}

export interface TagNested {
  id: number;
  name: string;
  slug: string;
}

export interface CategoryNested {
  id: number;
  name: string;
  slug: string;
}

export interface ProductListItem {
  id: number;
  name: string;
  slug: string;
  price: Money;
  compare_at_price?: Money | null;
  stock_status: StockStatus | string;
  primary_image_thumbnail?: string | null;
}

export interface ProductDetail {
  id: number;
  name: string;
  slug: string;
  sku?: string | null;
  description?: string | null;
  price: Money;
  compare_at_price?: Money | null;
  stock_status: StockStatus | string;
  stock_quantity?: number | null;
  is_featured: boolean;
  is_active: boolean;
  display_order: number;
  view_count: number;
  inquiry_count: number;
  deleted_at?: string | null;
  created_at: string;
  updated_at: string;
  category?: CategoryNested | null;
  images: ProductImageRead[];
  sizes: SizeNested[];
  colors: ColorNested[];
  tags: TagNested[];
  attributes: ProductAttributeRead[];
}

export interface StoreSettingsRead {
  id: number;
  store_name: string;
  tagline?: string | null;
  description?: string | null;
  whatsapp_number: string;
  whatsapp_message_template: string;
  instagram_handle?: string | null;
  instagram_url?: string | null;
  facebook_url?: string | null;
  tiktok_url?: string | null;
  address_text?: string | null;
  city?: string | null;
  latitude?: Money | null;
  longitude?: Money | null;
  google_maps_url?: string | null;
  delivery_policy_text?: string | null;
  delivery_fee_default?: Money | null;
  free_delivery_threshold?: Money | null;
  currency_code: string;
  opening_hours?: Record<string, unknown> | null;
  logo_path?: string | null;
  cover_path?: string | null;
  updated_at: string;
}

export interface InquiryResponse {
  product_id: number;
  inquiry_count: number;
}
