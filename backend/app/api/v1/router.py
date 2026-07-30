from fastapi import APIRouter

from app.api.v1.endpoints import health, auth
from app.api.v1.endpoints.admin import (
    categories as admin_categories,
    tags as admin_tags,
    sizes as admin_sizes,
    colors as admin_colors,
    delivery_zones as admin_delivery_zones,
    store_settings as admin_store_settings,
    products as admin_products,
)
from app.api.v1.endpoints.catalog import (
    categories as catalog_categories,
    tags as catalog_tags,
    sizes as catalog_sizes,
    colors as catalog_colors,
    delivery_zones as catalog_delivery_zones,
    store_settings as catalog_store_settings,
    products as catalog_products,
)

api_router = APIRouter()

api_router.include_router(health.router, prefix="/health", tags=["Health"])

# Auth
api_router.include_router(auth.router, prefix="/auth", tags=["Auth"])

# Admin
api_router.include_router(admin_categories.router, prefix="/admin/categories", tags=["Admin Categories"])
api_router.include_router(admin_tags.router, prefix="/admin/tags", tags=["Admin Tags"])
api_router.include_router(admin_sizes.router, prefix="/admin/sizes", tags=["Admin Sizes"])
api_router.include_router(admin_colors.router, prefix="/admin/colors", tags=["Admin Colors"])
api_router.include_router(admin_delivery_zones.router, prefix="/admin/delivery-zones", tags=["Admin Delivery Zones"])
api_router.include_router(admin_store_settings.router, prefix="/admin/store-settings", tags=["Admin Store Settings"])
api_router.include_router(admin_products.router, prefix="/admin/products", tags=["Admin Products"])

# Catalog (Public)
api_router.include_router(catalog_categories.router, prefix="/catalog/categories", tags=["Catalog Categories"])
api_router.include_router(catalog_tags.router, prefix="/catalog/tags", tags=["Catalog Tags"])
api_router.include_router(catalog_sizes.router, prefix="/catalog/sizes", tags=["Catalog Sizes"])
api_router.include_router(catalog_colors.router, prefix="/catalog/colors", tags=["Catalog Colors"])
api_router.include_router(catalog_delivery_zones.router, prefix="/catalog/delivery-zones", tags=["Catalog Delivery Zones"])
api_router.include_router(catalog_store_settings.router, prefix="/catalog/store-settings", tags=["Catalog Store Settings"])
api_router.include_router(catalog_products.router, prefix="/catalog/products", tags=["Catalog Products"])

