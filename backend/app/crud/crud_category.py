from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import UploadFile
from sqlalchemy.exc import IntegrityError

from app.db.models.catalog import Category
from app.schemas.category import CategoryCreate, CategoryUpdate
from app.utils.slugify import slugify, ensure_unique_slug
from app.services.image_processing import process_and_save_image, delete_image_files

async def get(db: AsyncSession, category_id: int) -> Optional[Category]:
    return await db.get(Category, category_id)

async def get_by_slug(db: AsyncSession, slug: str) -> Optional[Category]:
    stmt = select(Category).where(Category.slug == slug)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()

async def get_multi(db: AsyncSession, skip: int = 0, limit: int = 100, active_only: bool = False) -> List[Category]:
    stmt = select(Category).order_by(Category.display_order)
    if active_only:
        stmt = stmt.where(Category.is_active == True)
    stmt = stmt.offset(skip).limit(limit)
    result = await db.execute(stmt)
    return list(result.scalars().all())

async def create(db: AsyncSession, obj_in: CategoryCreate, image: Optional[UploadFile] = None) -> Category:
    db_obj = Category(**obj_in.model_dump())
    
    base_slug = slugify(db_obj.name)
    db_obj.slug = await ensure_unique_slug(db, Category, base_slug)
    
    db.add(db_obj)
    await db.commit()
    await db.refresh(db_obj)
    
    if image:
        variants = ["thumbnail", "original"]
        results = process_and_save_image(image, "categories", db_obj.id, variants)
        db_obj.image_path = results.get("original", {}).get("path")
        db_obj.thumbnail_path = results.get("thumbnail", {}).get("path")
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        
    return db_obj

async def update(db: AsyncSession, db_obj: Category, obj_in: CategoryUpdate, image: Optional[UploadFile] = None) -> Category:
    update_data = obj_in.model_dump(exclude_unset=True, exclude_none=True)
    
    if "name" in update_data and update_data["name"] != db_obj.name:
        base_slug = slugify(update_data["name"])
        db_obj.slug = await ensure_unique_slug(db, Category, base_slug)
        
    for field, value in update_data.items():
        setattr(db_obj, field, value)
        
    if image:
        old_paths = filter(None, [db_obj.image_path, db_obj.thumbnail_path])
        variants = ["thumbnail", "original"]
        results = process_and_save_image(image, "categories", db_obj.id, variants)
        db_obj.image_path = results.get("original", {}).get("path")
        db_obj.thumbnail_path = results.get("thumbnail", {}).get("path")
        
        # Cleanup old images
        if old_paths:
            delete_image_files(list(old_paths))
            
    db.add(db_obj)
    await db.commit()
    await db.refresh(db_obj)
    return db_obj

async def delete(db: AsyncSession, id: int) -> bool:
    db_obj = await get(db, id)
    if not db_obj:
        return False
        
    paths_to_delete = filter(None, [db_obj.image_path, db_obj.thumbnail_path])
    
    try:
        await db.delete(db_obj)
        await db.commit()
    except IntegrityError as e:
        await db.rollback()
        raise e
        
    if paths_to_delete:
        delete_image_files(list(paths_to_delete))
        
    return True
