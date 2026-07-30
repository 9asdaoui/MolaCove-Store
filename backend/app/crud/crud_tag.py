from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.db.models.catalog import Tag
from app.schemas.tag import TagCreate, TagUpdate
from app.utils.slugify import slugify, ensure_unique_slug

async def get(db: AsyncSession, id: int) -> Optional[Tag]:
    return await db.get(Tag, id)

async def get_by_slug(db: AsyncSession, slug: str) -> Optional[Tag]:
    stmt = select(Tag).where(Tag.slug == slug)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()

async def get_multi(db: AsyncSession, skip: int = 0, limit: int = 100) -> List[Tag]:
    stmt = select(Tag).order_by(Tag.display_order).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return list(result.scalars().all())

async def create(db: AsyncSession, obj_in: TagCreate) -> Tag:
    db_obj = Tag(**obj_in.model_dump())
    base_slug = slugify(db_obj.name)
    db_obj.slug = await ensure_unique_slug(db, Tag, base_slug)
    db.add(db_obj)
    await db.commit()
    await db.refresh(db_obj)
    return db_obj

async def update(db: AsyncSession, db_obj: Tag, obj_in: TagUpdate) -> Tag:
    update_data = obj_in.model_dump(exclude_unset=True)
    if "name" in update_data and update_data["name"] != db_obj.name:
        base_slug = slugify(update_data["name"])
        db_obj.slug = await ensure_unique_slug(db, Tag, base_slug)
    for field, value in update_data.items():
        setattr(db_obj, field, value)
    db.add(db_obj)
    await db.commit()
    await db.refresh(db_obj)
    return db_obj

async def delete(db: AsyncSession, id: int) -> bool:
    db_obj = await get(db, id)
    if not db_obj:
        return False
    try:
        await db.delete(db_obj)
        await db.commit()
    except IntegrityError as e:
        await db.rollback()
        raise e
    return True
