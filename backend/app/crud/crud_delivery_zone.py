from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.db.models.catalog import DeliveryZone
from app.schemas.delivery_zone import DeliveryZoneCreate, DeliveryZoneUpdate

async def get(db: AsyncSession, id: int) -> Optional[DeliveryZone]:
    return await db.get(DeliveryZone, id)

async def get_multi(db: AsyncSession, skip: int = 0, limit: int = 100, active_only: bool = False) -> List[DeliveryZone]:
    stmt = select(DeliveryZone).order_by(DeliveryZone.display_order)
    if active_only:
        stmt = stmt.where(DeliveryZone.is_active == True)
    stmt = stmt.offset(skip).limit(limit)
    result = await db.execute(stmt)
    return list(result.scalars().all())

async def create(db: AsyncSession, obj_in: DeliveryZoneCreate) -> DeliveryZone:
    db_obj = DeliveryZone(**obj_in.model_dump())
    db.add(db_obj)
    await db.commit()
    await db.refresh(db_obj)
    return db_obj

async def update(db: AsyncSession, db_obj: DeliveryZone, obj_in: DeliveryZoneUpdate) -> DeliveryZone:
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
