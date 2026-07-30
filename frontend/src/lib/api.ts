import type {
  CategoryRead,
  InquiryResponse,
  ProductDetail,
  ProductListItem,
  StoreSettingsRead,
} from "@/types/catalog";

/**
 * Central API client – wraps fetch with base URL and JSON helpers.
 * Uses the NEXT_PUBLIC_API_URL env var (falls back to localhost:8000).
 */

const BASE_URL =
  (process.env.NEXT_PUBLIC_API_URL ?? (typeof window === "undefined" ? "http://backend:8000" : "http://localhost:8000")).replace(/\/$/, "");

export function getApiBaseUrl() {
  return BASE_URL;
}

export function buildImageUrl(path?: string | null): string | null {
  if (!path) {
    return null;
  }

  if (/^https?:\/\//i.test(path)) {
    return path;
  }

  const normalized = path.replace(/^\/+/, "");
  if (normalized.startsWith("uploads/")) {
    return `${BASE_URL}/${normalized}`;
  }

  return `${BASE_URL}/uploads/${normalized}`;
}

async function request<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const url = `${BASE_URL}${path.startsWith("/") ? path : `/${path}`}`;
  const res = await fetch(url, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers ?? {}),
    },
    ...options,
  });

  if (!res.ok) {
    const errorText = await res.text();
    throw new Error(errorText || `HTTP ${res.status}`);
  }

  return res.json() as Promise<T>;
}

export const api = {
  get: <T>(path: string, options?: RequestInit) => request<T>(path, options),
  post: <T>(path: string, body: unknown, options?: RequestInit) =>
    request<T>(path, { method: "POST", body: JSON.stringify(body), ...(options ?? {}) }),
  put: <T>(path: string, body: unknown, options?: RequestInit) =>
    request<T>(path, { method: "PUT", body: JSON.stringify(body), ...(options ?? {}) }),
  delete: <T>(path: string, options?: RequestInit) => request<T>(path, { method: "DELETE", ...(options ?? {}) }),
};

function buildQueryString(params: Record<string, string | number | boolean | undefined | null>) {
  const searchParams = new URLSearchParams();

  Object.entries(params).forEach(([key, value]) => {
    if (value === undefined || value === null) {
      return;
    }

    searchParams.set(key, value === true ? "true" : value === false ? "false" : String(value));
  });

  const queryString = searchParams.toString();
  return queryString ? `?${queryString}` : "";
}

export async function getCatalogCategories(options?: RequestInit): Promise<CategoryRead[]> {
  try {
    return await api.get<CategoryRead[]>("/api/v1/catalog/categories", options);
  } catch {
    return [];
  }
}

export async function getCategoryBySlug(slug: string, options?: RequestInit): Promise<CategoryRead | null> {
  try {
    return await api.get<CategoryRead>(`/api/v1/catalog/categories/${slug}`, options);
  } catch {
    return null;
  }
}

export async function getProducts(
  params: {
    categorySlug?: string;
    tagSlug?: string;
    search?: string;
    isFeatured?: boolean;
    limit?: number;
    sort?: string;
  } = {},
  options?: RequestInit
): Promise<ProductListItem[]> {
  const queryString = buildQueryString({
    category_slug: params.categorySlug,
    tag_slug: params.tagSlug,
    search: params.search,
    is_featured: params.isFeatured,
    limit: params.limit,
    sort: params.sort,
  });

  try {
    return await api.get<ProductListItem[]>(`/api/v1/catalog/products${queryString}`, options);
  } catch {
    return [];
  }
}

export async function getProductBySlug(slug: string, options?: RequestInit): Promise<ProductDetail | null> {
  try {
    return await api.get<ProductDetail>(`/api/v1/catalog/products/${slug}`, options);
  } catch {
    return null;
  }
}

export async function getStoreSettings(options?: RequestInit): Promise<StoreSettingsRead | null> {
  try {
    return await api.get<StoreSettingsRead>("/api/v1/catalog/store-settings", options);
  } catch {
    return null;
  }
}

export async function postProductInquiry(productId: number): Promise<InquiryResponse | null> {
  try {
    return await api.post<InquiryResponse>(`/api/v1/catalog/products/${productId}/inquiry`, {});
  } catch {
    return null;
  }
}
