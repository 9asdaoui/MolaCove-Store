from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.crud import crud_delivery_zone
from app.schemas.delivery_zone import DeliveryZoneRead

router = APIRouter()

@router.get("/", response_model=List[DeliveryZoneRead])
async def read_delivery_zones(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(deps.get_db)
):
    delivery_zones = await crud_delivery_zone.get_multi(db, skip=skip, limit=limit, active_only=True)
    return delivery_zones
