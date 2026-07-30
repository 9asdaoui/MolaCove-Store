"""
crud_product_image.py — CRUD for product_images.

Handles image upload (via process_and_save_image), primary promotion,
reordering, and deletion (with file cleanup via delete_image_files).
"""
from typing import List, Optional

from fastapi import UploadFile, HTTPException, status
from sqlalchemy import select, update as sa_update
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.catalog import ProductImage, Product
from app.services.image_processing import process_and_save_image, delete_image_files
from app.schemas.product_image import ProductImageUpdate


async def _count_product_images(db: AsyncSession, product_id: int) -> int:
    result = await db.execute(
        select(ProductImage).where(ProductImage.product_id == product_id)
    )
    return len(result.scalars().all())


async def add_image(
    db: AsyncSession, product_id: int, file: UploadFile
) -> ProductImage:
    """
    Process and upload an image for a product.
    Forces is_primary=True if this is the first image.
    """
    product = await db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    # Count existing images to determine if this should be primary
    existing_count = await _count_product_images(db, product_id)
    is_first = existing_count == 0

    variants = process_and_save_image(file, "products", product_id, ["thumbnail", "medium", "original"])

    img_row = ProductImage(
        product_id=product_id,
        original_path=variants.get("original", {}).get("path", ""),
        medium_path=variants.get("medium", {}).get("path", ""),
        thumbnail_path=variants.get("thumbnail", {}).get("path", ""),
        width=variants.get("original", {}).get("width"),
        height=variants.get("original", {}).get("height"),
        is_primary=is_first,
        display_order=existing_count,
    )

    db.add(img_row)
    await db.commit()
    await db.refresh(img_row)
    return img_row


async def get_image(db: AsyncSession, image_id: int) -> Optional[ProductImage]:
    return await db.get(ProductImage, image_id)


async def set_primary(db: AsyncSession, product_id: int, image_id: int) -> ProductImage:
    """
    Mark image_id as primary for product_id.
    Unsets any currently-primary image first to satisfy the partial unique index.
    """
    # Unset current primary (if any)
    await db.execute(
        sa_update(ProductImage)
        .where(ProductImage.product_id == product_id, ProductImage.is_primary == True)
        .values(is_primary=False)
    )

    # Set new primary
    target = await db.get(ProductImage, image_id)
    if not target or target.product_id != product_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Image not found")

    target.is_primary = True
    db.add(target)
    await db.commit()
    await db.refresh(target)
    return target


async def update_image(
    db: AsyncSession, product_id: int, image_id: int, obj_in: ProductImageUpdate
) -> ProductImage:
    """Update is_primary and/or display_order."""
    img = await db.get(ProductImage, image_id)
    if not img or img.product_id != product_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Image not found")

    if obj_in.is_primary is True:
        return await set_primary(db, product_id, image_id)

    if obj_in.display_order is not None:
        img.display_order = obj_in.display_order
        db.add(img)
        await db.commit()
        await db.refresh(img)

    return img


async def reorder_images(
    db: AsyncSession, product_id: int, items: List[dict]
) -> None:
    """
    Bulk update display_order.
    items: [{"id": int, "display_order": int}, ...]
    """
    for item in items:
        await db.execute(
            sa_update(ProductImage)
            .where(ProductImage.id == item["id"], ProductImage.product_id == product_id)
            .values(display_order=item["display_order"])
        )
    await db.commit()


async def delete_image(db: AsyncSession, product_id: int, image_id: int) -> bool:
    """
    Delete an image: removes files from disk, removes the DB row.
    If the deleted image was primary, promotes the next image (by display_order).
    """
    img = await db.get(ProductImage, image_id)
    if not img or img.product_id != product_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Image not found")

    was_primary = img.is_primary

    # Delete files from disk
    delete_image_files([img.thumbnail_path, img.medium_path, img.original_path])

    await db.delete(img)
    await db.commit()

    # Promote next image if deleted was primary
    if was_primary:
        result = await db.execute(
            select(ProductImage)
            .where(ProductImage.product_id == product_id)
            .order_by(ProductImage.display_order)
            .limit(1)
        )
        next_img = result.scalar_one_or_none()
        if next_img:
            # Unset any lingering primary flags first (safety)
            await db.execute(
                sa_update(ProductImage)
                .where(ProductImage.product_id == product_id, ProductImage.is_primary == True)
                .values(is_primary=False)
            )
            next_img.is_primary = True
            db.add(next_img)
            await db.commit()

    return True
