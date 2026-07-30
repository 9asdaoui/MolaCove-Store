"""
admin/products.py — Admin product endpoints.

All routes require a valid admin JWT (get_current_admin_user dependency).
Provides full CRUD: create, read, update, soft-delete, restore, hard-delete,
image management, M2M sync (sizes/colors/tags), attributes, and bulk reorder.
"""
from typing import List, Optional

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.crud import crud_product, crud_product_image
from app.db.models.admin import AdminUser
from app.schemas.product import (
    ProductCreate, ProductUpdate, ProductDetail, ProductListItem,
    IDListPayload, ProductReorderItem,
)
from app.schemas.product_image import ProductImageRead, ProductImageUpdate
from app.schemas.product_attribute import (
    ProductAttributeCreate, ProductAttributeUpdate, ProductAttributeRead
)

router = APIRouter()


# ─── helpers ─────────────────────────────────────────────────────────────────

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


# ─── product CRUD ────────────────────────────────────────────────────────────

@router.post("/", response_model=ProductDetail, status_code=status.HTTP_201_CREATED)
async def create_product(
    obj_in: ProductCreate,
    db: AsyncSession = Depends(deps.get_db),
    _: AdminUser = Depends(deps.get_current_admin_user),
):
    product = await crud_product.create(db, obj_in)
    return await crud_product.get_detail(db, product.id)


@router.get("/", response_model=List[ProductListItem])
async def list_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    include_deleted: bool = Query(False),
    category_slug: Optional[str] = None,
    tag_slug: Optional[str] = None,
    size_id: Optional[int] = None,
    color_id: Optional[int] = None,
    search: Optional[str] = None,
    is_featured: Optional[bool] = None,
    sort: str = Query("display_order", pattern="^(display_order|newest|price_asc|price_desc)$"),
    db: AsyncSession = Depends(deps.get_db),
    _: AdminUser = Depends(deps.get_current_admin_user),
):
    """Admin list — sees everything (inactive included), optionally soft-deleted."""
    products = await crud_product.get_multi(
        db,
        skip=skip, limit=limit,
        active_only=False,
        include_deleted=include_deleted,
        category_slug=category_slug,
        tag_slug=tag_slug,
        size_id=size_id,
        color_id=color_id,
        search=search,
        is_featured=is_featured,
        sort=sort,
    )
    return [_to_list_item(p) for p in products]


@router.get("/{product_id}", response_model=ProductDetail)
async def get_product(
    product_id: int,
    db: AsyncSession = Depends(deps.get_db),
    _: AdminUser = Depends(deps.get_current_admin_user),
):
    return await crud_product.get_detail(db, product_id)


@router.patch("/{product_id}", response_model=ProductDetail)
async def update_product(
    product_id: int,
    obj_in: ProductUpdate,
    db: AsyncSession = Depends(deps.get_db),
    _: AdminUser = Depends(deps.get_current_admin_user),
):
    p = await crud_product.get(db, product_id)
    if not p:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    await crud_product.update(db, p, obj_in)
    return await crud_product.get_detail(db, product_id)


@router.delete("/{product_id}", response_model=ProductDetail)
async def soft_delete_product(
    product_id: int,
    db: AsyncSession = Depends(deps.get_db),
    _: AdminUser = Depends(deps.get_current_admin_user),
):
    p = await crud_product.soft_delete(db, product_id)
    return await crud_product.get_detail(db, p.id)


@router.post("/{product_id}/restore", response_model=ProductDetail)
async def restore_product(
    product_id: int,
    db: AsyncSession = Depends(deps.get_db),
    _: AdminUser = Depends(deps.get_current_admin_user),
):
    p = await crud_product.restore(db, product_id)
    return await crud_product.get_detail(db, p.id)


@router.delete("/{product_id}/permanent", status_code=status.HTTP_204_NO_CONTENT)
async def hard_delete_product(
    product_id: int,
    db: AsyncSession = Depends(deps.get_db),
    _: AdminUser = Depends(deps.get_current_admin_user),
):
    await crud_product.hard_delete(db, product_id)


@router.patch("/reorder/bulk", status_code=status.HTTP_204_NO_CONTENT)
async def reorder_products(
    items: List[ProductReorderItem],
    db: AsyncSession = Depends(deps.get_db),
    _: AdminUser = Depends(deps.get_current_admin_user),
):
    await crud_product.reorder(db, items)


# ─── M2M sync ─────────────────────────────────────────────────────────────────

@router.put("/{product_id}/sizes", status_code=status.HTTP_204_NO_CONTENT)
async def sync_sizes(
    product_id: int,
    payload: IDListPayload,
    db: AsyncSession = Depends(deps.get_db),
    _: AdminUser = Depends(deps.get_current_admin_user),
):
    await crud_product.replace_sizes(db, product_id, payload.ids)


@router.put("/{product_id}/colors", status_code=status.HTTP_204_NO_CONTENT)
async def sync_colors(
    product_id: int,
    payload: IDListPayload,
    db: AsyncSession = Depends(deps.get_db),
    _: AdminUser = Depends(deps.get_current_admin_user),
):
    await crud_product.replace_colors(db, product_id, payload.ids)


@router.put("/{product_id}/tags", status_code=status.HTTP_204_NO_CONTENT)
async def sync_tags(
    product_id: int,
    payload: IDListPayload,
    db: AsyncSession = Depends(deps.get_db),
    _: AdminUser = Depends(deps.get_current_admin_user),
):
    await crud_product.replace_tags(db, product_id, payload.ids)


# ─── image management ─────────────────────────────────────────────────────────

@router.post("/{product_id}/images", response_model=ProductImageRead, status_code=status.HTTP_201_CREATED)
async def upload_image(
    product_id: int,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(deps.get_db),
    _: AdminUser = Depends(deps.get_current_admin_user),
):
    return await crud_product_image.add_image(db, product_id, file)


@router.patch("/{product_id}/images/{image_id}", response_model=ProductImageRead)
async def update_image(
    product_id: int,
    image_id: int,
    obj_in: ProductImageUpdate,
    db: AsyncSession = Depends(deps.get_db),
    _: AdminUser = Depends(deps.get_current_admin_user),
):
    return await crud_product_image.update_image(db, product_id, image_id, obj_in)


@router.delete("/{product_id}/images/{image_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_image(
    product_id: int,
    image_id: int,
    db: AsyncSession = Depends(deps.get_db),
    _: AdminUser = Depends(deps.get_current_admin_user),
):
    await crud_product_image.delete_image(db, product_id, image_id)


# ─── attributes ───────────────────────────────────────────────────────────────

@router.post("/{product_id}/attributes", response_model=ProductAttributeRead, status_code=status.HTTP_201_CREATED)
async def add_attribute(
    product_id: int,
    obj_in: ProductAttributeCreate,
    db: AsyncSession = Depends(deps.get_db),
    _: AdminUser = Depends(deps.get_current_admin_user),
):
    return await crud_product.add_attribute(db, product_id, obj_in)


@router.patch("/{product_id}/attributes/{attribute_id}", response_model=ProductAttributeRead)
async def update_attribute(
    product_id: int,
    attribute_id: int,
    obj_in: ProductAttributeUpdate,
    db: AsyncSession = Depends(deps.get_db),
    _: AdminUser = Depends(deps.get_current_admin_user),
):
    return await crud_product.update_attribute(db, attribute_id, obj_in)


@router.delete("/{product_id}/attributes/{attribute_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_attribute(
    product_id: int,
    attribute_id: int,
    db: AsyncSession = Depends(deps.get_db),
    _: AdminUser = Depends(deps.get_current_admin_user),
):
    await crud_product.delete_attribute(db, attribute_id)
