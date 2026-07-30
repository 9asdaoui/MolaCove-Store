"""
crud_product.py — CRUD for products.

Covers: create, get, update, soft_delete, restore, hard_delete,
get_multi with filters, and M2M sync (sizes/colors/tags) and attribute management.
"""
from datetime import datetime
from typing import Optional, List

from fastapi import HTTPException, status
from sqlalchemy import select, update as sa_update, delete
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models.catalog import (
    Category, Product, ProductImage,
    ProductSize, ProductColor, ProductTag,
    ProductAttribute, ProductInquiry, Size, Color, Tag,
)
from app.schemas.product import ProductCreate, ProductUpdate, ProductReorderItem
from app.schemas.product_attribute import ProductAttributeCreate, ProductAttributeUpdate
from app.utils.slugify import slugify, ensure_unique_slug
from app.services.image_processing import delete_image_files


# ─── helpers ─────────────────────────────────────────────────────────────────

async def _get_or_404(db: AsyncSession, product_id: int) -> Product:
    p = await db.get(Product, product_id)
    if not p:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return p


async def _load_full(db: AsyncSession, product_id: int) -> Product:
    """Load product with all relationships for detail/admin views."""
    stmt = (
        select(Product)
        .where(Product.id == product_id)
        .options(
            selectinload(Product.category),
            selectinload(Product.images),
            selectinload(Product.sizes),
            selectinload(Product.colors),
            selectinload(Product.tags),
            selectinload(Product.attributes),
        )
    )
    result = await db.execute(stmt)
    p = result.scalar_one_or_none()
    if not p:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return p


# ─── read operations ─────────────────────────────────────────────────────────

async def get(db: AsyncSession, product_id: int) -> Optional[Product]:
    return await db.get(Product, product_id)


async def get_by_slug(db: AsyncSession, slug: str) -> Optional[Product]:
    stmt = select(Product).where(Product.slug == slug)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def get_detail(db: AsyncSession, product_id: int) -> Product:
    return await _load_full(db, product_id)


async def get_detail_by_slug(db: AsyncSession, slug: str) -> Optional[Product]:
    stmt = (
        select(Product)
        .where(Product.slug == slug)
        .options(
            selectinload(Product.category),
            selectinload(Product.images),
            selectinload(Product.sizes),
            selectinload(Product.colors),
            selectinload(Product.tags),
            selectinload(Product.attributes),
        )
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def get_multi(
    db: AsyncSession,
    *,
    skip: int = 0,
    limit: int = 50,
    active_only: bool = True,
    include_deleted: bool = False,
    category_slug: Optional[str] = None,
    tag_slug: Optional[str] = None,
    size_id: Optional[int] = None,
    color_id: Optional[int] = None,
    search: Optional[str] = None,
    is_featured: Optional[bool] = None,
    sort: str = "display_order",  # "display_order" | "newest" | "price_asc" | "price_desc"
) -> List[Product]:
    stmt = (
        select(Product)
        .options(selectinload(Product.images))
    )

    if active_only:
        stmt = stmt.where(Product.is_active == True)

    if not include_deleted:
        stmt = stmt.where(Product.deleted_at == None)

    if category_slug:
        cat_stmt = select(Category.id).where(Category.slug == category_slug)
        cat_result = await db.execute(cat_stmt)
        cat_id = cat_result.scalar_one_or_none()
        if cat_id is not None:
            stmt = stmt.where(Product.category_id == cat_id)
        else:
            return []  # category not found → empty result

    if tag_slug:
        tag_stmt = select(Tag.id).where(Tag.slug == tag_slug)
        tag_result = await db.execute(tag_stmt)
        tag_id = tag_result.scalar_one_or_none()
        if tag_id is not None:
            stmt = stmt.where(
                Product.id.in_(
                    select(ProductTag.product_id).where(ProductTag.tag_id == tag_id)
                )
            )
        else:
            return []

    if size_id is not None:
        stmt = stmt.where(
            Product.id.in_(
                select(ProductSize.product_id).where(ProductSize.size_id == size_id)
            )
        )

    if color_id is not None:
        stmt = stmt.where(
            Product.id.in_(
                select(ProductColor.product_id).where(ProductColor.color_id == color_id)
            )
        )

    if search:
        stmt = stmt.where(Product.name.ilike(f"%{search}%"))

    if is_featured is not None:
        stmt = stmt.where(Product.is_featured == is_featured)

    # Sorting
    if sort == "newest":
        stmt = stmt.order_by(Product.created_at.desc())
    elif sort == "price_asc":
        stmt = stmt.order_by(Product.price.asc())
    elif sort == "price_desc":
        stmt = stmt.order_by(Product.price.desc())
    else:
        stmt = stmt.order_by(Product.display_order, Product.id)

    stmt = stmt.offset(skip).limit(limit)
    result = await db.execute(stmt)
    return list(result.scalars().all())


# ─── create / update ─────────────────────────────────────────────────────────

async def create(db: AsyncSession, obj_in: ProductCreate) -> Product:
    # Validate category_id exists
    cat = await db.get(Category, obj_in.category_id)
    if not cat:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"category_id {obj_in.category_id} does not exist"
        )

    data = obj_in.model_dump()
    db_obj = Product(**data)

    base_slug = slugify(db_obj.name)
    db_obj.slug = await ensure_unique_slug(db, Product, base_slug)

    db.add(db_obj)
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        if "sku" in str(exc.orig).lower():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"A product with SKU '{obj_in.sku}' already exists"
            )
        raise
    await db.refresh(db_obj)
    return db_obj


async def update(db: AsyncSession, db_obj: Product, obj_in: ProductUpdate) -> Product:
    update_data = obj_in.model_dump(exclude_unset=True, exclude_none=True)

    # Validate category if changed
    if "category_id" in update_data:
        cat = await db.get(Category, update_data["category_id"])
        if not cat:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"category_id {update_data['category_id']} does not exist"
            )

    # Reslug if name changed
    if "name" in update_data and update_data["name"] != db_obj.name:
        base_slug = slugify(update_data["name"])
        db_obj.slug = await ensure_unique_slug(db, Product, base_slug)

    for field, value in update_data.items():
        setattr(db_obj, field, value)

    db_obj.updated_at = datetime.utcnow()  # noqa: DTZ003
    db.add(db_obj)
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        if "sku" in str(exc.orig).lower():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A product with that SKU already exists"
            )
        raise
    await db.refresh(db_obj)
    return db_obj


# ─── soft delete / restore ───────────────────────────────────────────────────

async def soft_delete(db: AsyncSession, product_id: int) -> Product:
    p = await _get_or_404(db, product_id)
    p.deleted_at = datetime.utcnow()
    db.add(p)
    await db.commit()
    await db.refresh(p)
    return p


async def restore(db: AsyncSession, product_id: int) -> Product:
    p = await _get_or_404(db, product_id)
    p.deleted_at = None
    db.add(p)
    await db.commit()
    await db.refresh(p)
    return p


async def hard_delete(db: AsyncSession, product_id: int) -> None:
    """Permanent delete — only allowed if already soft-deleted."""
    p = await _get_or_404(db, product_id)
    if p.deleted_at is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Product must be soft-deleted before permanent deletion"
        )

    # Collect all image paths for file cleanup
    images_result = await db.execute(
        select(ProductImage).where(ProductImage.product_id == product_id)
    )
    images = list(images_result.scalars().all())

    paths = []
    for img in images:
        paths.extend([img.thumbnail_path, img.medium_path, img.original_path])

    # Delete from DB (cascade handles pivot tables)
    await db.delete(p)
    await db.commit()

    # Clean up files after successful DB delete
    if paths:
        delete_image_files(paths)


# ─── reorder ────────────────────────────────────────────────────────────────

async def reorder(db: AsyncSession, items: List[ProductReorderItem]) -> None:
    for item in items:
        await db.execute(
            sa_update(Product)
            .where(Product.id == item.id)
            .values(display_order=item.display_order)
        )
    await db.commit()


# ─── M2M sync ────────────────────────────────────────────────────────────────

async def replace_sizes(db: AsyncSession, product_id: int, size_ids: List[int]) -> None:
    await db.execute(delete(ProductSize).where(ProductSize.product_id == product_id))
    for sid in size_ids:
        db.add(ProductSize(product_id=product_id, size_id=sid))
    await db.commit()


async def replace_colors(db: AsyncSession, product_id: int, color_ids: List[int]) -> None:
    await db.execute(delete(ProductColor).where(ProductColor.product_id == product_id))
    for cid in color_ids:
        db.add(ProductColor(product_id=product_id, color_id=cid))
    await db.commit()


async def replace_tags(db: AsyncSession, product_id: int, tag_ids: List[int]) -> None:
    await db.execute(delete(ProductTag).where(ProductTag.product_id == product_id))
    for tid in tag_ids:
        db.add(ProductTag(product_id=product_id, tag_id=tid))
    await db.commit()


# ─── attributes ──────────────────────────────────────────────────────────────

async def add_attribute(
    db: AsyncSession, product_id: int, obj_in: ProductAttributeCreate
) -> ProductAttribute:
    await _get_or_404(db, product_id)
    attr = ProductAttribute(product_id=product_id, **obj_in.model_dump())
    db.add(attr)
    await db.commit()
    await db.refresh(attr)
    return attr


async def update_attribute(
    db: AsyncSession, attribute_id: int, obj_in: ProductAttributeUpdate
) -> ProductAttribute:
    attr = await db.get(ProductAttribute, attribute_id)
    if not attr:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Attribute not found")
    update_data = obj_in.model_dump(exclude_unset=True, exclude_none=True)
    for field, value in update_data.items():
        setattr(attr, field, value)
    db.add(attr)
    await db.commit()
    await db.refresh(attr)
    return attr


async def delete_attribute(db: AsyncSession, attribute_id: int) -> None:
    attr = await db.get(ProductAttribute, attribute_id)
    if not attr:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Attribute not found")
    await db.delete(attr)
    await db.commit()


# ─── public catalog operations ───────────────────────────────────────────────

async def increment_view_count(db: AsyncSession, product_id: int) -> None:
    """Single UPDATE — no read-then-write race."""
    await db.execute(
        sa_update(Product)
        .where(Product.id == product_id)
        .values(view_count=Product.view_count + 1)
    )
    await db.commit()


async def log_inquiry(db: AsyncSession, product_id: int) -> Product:
    """
    Increment inquiry_count and insert a product_inquiries row atomically.
    Returns the updated product.
    """
    p = await db.get(Product, product_id)
    if not p or not p.is_active or p.deleted_at is not None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found or unavailable"
        )

    # Atomic increment + log in one transaction
    await db.execute(
        sa_update(Product)
        .where(Product.id == product_id)
        .values(inquiry_count=Product.inquiry_count + 1)
    )
    db.add(ProductInquiry(product_id=product_id))
    await db.commit()
    await db.refresh(p)
    return p
