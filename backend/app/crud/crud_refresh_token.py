from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timezone

from app.db.models.admin import RefreshToken

async def get_by_token_hash(db: AsyncSession, token_hash: str) -> Optional[RefreshToken]:
    stmt = select(RefreshToken).where(RefreshToken.token_hash == token_hash)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()

async def create(db: AsyncSession, admin_user_id: int, token_hash: str, expires_at: datetime) -> RefreshToken:
    db_obj = RefreshToken(
        admin_user_id=admin_user_id,
        token_hash=token_hash,
        expires_at=expires_at
    )
    db.add(db_obj)
    await db.commit()
    await db.refresh(db_obj)
    return db_obj

async def revoke(db: AsyncSession, db_obj: RefreshToken) -> RefreshToken:
    db_obj.revoked_at = datetime.utcnow()
    db.add(db_obj)
    await db.commit()
    await db.refresh(db_obj)
    return db_obj
