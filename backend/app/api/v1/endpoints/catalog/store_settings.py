from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.crud import crud_store_settings
from app.schemas.store_settings import StoreSettingsRead

router = APIRouter()

@router.get("/", response_model=StoreSettingsRead)
async def read_store_settings(
    db: AsyncSession = Depends(deps.get_db)
):
    settings = await crud_store_settings.get(db)
    if not settings:
        raise HTTPException(status_code=404, detail="Store settings not found")
    return settings
