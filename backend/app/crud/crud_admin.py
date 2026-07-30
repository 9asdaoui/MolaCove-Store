from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timezone

from app.db.models.admin import AdminUser

async def get_by_email(db: AsyncSession, email: str) -> Optional[AdminUser]:
    stmt = select(AdminUser).where(AdminUser.email == email)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()

async def update_last_login(db: AsyncSession, db_obj: AdminUser) -> AdminUser:
    db_obj.last_login_at = datetime.utcnow()
    db.add(db_obj)
    await db.commit()
    await db.refresh(db_obj)
    return db_obj
