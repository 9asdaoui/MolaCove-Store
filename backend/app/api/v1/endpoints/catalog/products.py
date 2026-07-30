"""
catalog/products.py — Public catalog product endpoints.

No auth required. Always filters: is_active=True AND deleted_at IS NULL.
- GET  /                    → ProductListItem list (paginated + filtered)
- GET  /{slug}              → ProductDetail (also increments view_count atomically)
- POST /{id}/inquiry        → logs WhatsApp tap (increments count, inserts row)
"""
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.crud import crud_product
from app.schemas.product import ProductDetail, ProductListItem, InquiryResponse

router = APIRouter()


def _to_list_item(p) -> ProductListItem:
    primary = next((img for img in p.images if img.is_primary), None)
    if primary is None and p.images:
        primary = p.images[0]
    return ProductListItem(
        id=p.id,
        name=p.name,
        slug=p.slug,
        price=p.price,
        compare_at_price=p.compare_at_price,
        stock_status=p.stock_status,
        primary_image_thumbnail=primary.thumbnail_path if primary else None,
    )


@router.get("/", response_model=List[ProductListItem])
async def list_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    category_slug: Optional[str] = None,
    tag_slug: Optional[str] = None,
    size_id: Optional[int] = None,
    color_id: Optional[int] = None,
    search: Optional[str] = None,
    is_featured: Optional[bool] = None,
    sort: str = Query("display_order", pattern="^(display_order|newest|price_asc|price_desc)$"),
    db: AsyncSession = Depends(deps.get_db),
):
    """Public catalog list — only active, non-deleted products."""
    products = await crud_product.get_multi(
        db,
        skip=skip, limit=limit,
        active_only=True,
        include_deleted=False,
        category_slug=category_slug,
        tag_slug=tag_slug,
        size_id=size_id,
        color_id=color_id,
        search=search,
        is_featured=is_featured,
        sort=sort,
    )
    return [_to_list_item(p) for p in products]


@router.get("/{slug}", response_model=ProductDetail)
async def get_product(
    slug: str,
    db: AsyncSession = Depends(deps.get_db),
):
    """
    Public product detail page.
    Atomically increments view_count — no read-then-write race.
    """
    product = await crud_product.get_detail_by_slug(db, slug)
    if not product or not product.is_active or product.deleted_at is not None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    # Atomic view count increment — fire-and-forget style (single UPDATE)
    await crud_product.increment_view_count(db, product.id)

    return product


@router.post("/{product_id}/inquiry", response_model=InquiryResponse)
async def log_inquiry(
    product_id: int,
    db: AsyncSession = Depends(deps.get_db),
):
    """
    Log a WhatsApp inquiry tap.
    Increments product.inquiry_count and inserts a product_inquiries row.
    The WhatsApp URL itself is built on the frontend using store_settings data.
    """
    product = await crud_product.log_inquiry(db, product_id)
    return InquiryResponse(
        product_id=product.id,
        inquiry_count=product.inquiry_count,
    )
