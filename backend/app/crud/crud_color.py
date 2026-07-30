from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.db.models.catalog import Color
from app.schemas.color import ColorCreate, ColorUpdate

async def get(db: AsyncSession, id: int) -> Optional[Color]:
    return await db.get(Color, id)

async def get_multi(db: AsyncSession, skip: int = 0, limit: int = 100) -> List[Color]:
    stmt = select(Color).order_by(Color.display_order).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return list(result.scalars().all())

async def create(db: AsyncSession, obj_in: ColorCreate) -> Color:
    db_obj = Color(**obj_in.model_dump())
    db.add(db_obj)
    await db.commit()
    await db.refresh(db_obj)
    return db_obj

async def update(db: AsyncSession, db_obj: Color, obj_in: ColorUpdate) -> Color:
    update_data = obj_in.model_dump(exclude_unset=True)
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
