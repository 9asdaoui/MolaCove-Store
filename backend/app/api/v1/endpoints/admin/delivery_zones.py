from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from app.api import deps
from app.crud import crud_delivery_zone
from app.schemas.delivery_zone import DeliveryZoneRead, DeliveryZoneCreate, DeliveryZoneUpdate
from app.db.models.admin import AdminUser

router = APIRouter()

@router.get("/", response_model=List[DeliveryZoneRead])
async def read_delivery_zones(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(deps.get_db),
    current_user: AdminUser = Depends(deps.get_current_admin_user)
):
    delivery_zones = await crud_delivery_zone.get_multi(db, skip=skip, limit=limit)
    return delivery_zones

@router.post("/", response_model=DeliveryZoneRead)
async def create_delivery_zone(
    zone_in: DeliveryZoneCreate,
    db: AsyncSession = Depends(deps.get_db),
    current_user: AdminUser = Depends(deps.get_current_admin_user)
):
    zone = await crud_delivery_zone.create(db, obj_in=zone_in)
    return zone

@router.get("/{id}", response_model=DeliveryZoneRead)
async def read_delivery_zone(
    id: int,
    db: AsyncSession = Depends(deps.get_db),
    current_user: AdminUser = Depends(deps.get_current_admin_user)
):
    zone = await crud_delivery_zone.get(db, id=id)
    if not zone:
        raise HTTPException(status_code=404, detail="Delivery zone not found")
    return zone

@router.patch("/{id}", response_model=DeliveryZoneRead)
async def update_delivery_zone(
    id: int,
    zone_in: DeliveryZoneUpdate,
    db: AsyncSession = Depends(deps.get_db),
    current_user: AdminUser = Depends(deps.get_current_admin_user)
):
    zone = await crud_delivery_zone.get(db, id=id)
    if not zone:
        raise HTTPException(status_code=404, detail="Delivery zone not found")
    zone = await crud_delivery_zone.update(db, db_obj=zone, obj_in=zone_in)
    return zone

@router.delete("/{id}")
async def delete_delivery_zone(
    id: int,
    db: AsyncSession = Depends(deps.get_db),
    current_user: AdminUser = Depends(deps.get_current_admin_user)
):
    try:
        success = await crud_delivery_zone.delete(db, id=id)
        if not success:
            raise HTTPException(status_code=404, detail="Delivery zone not found")
    except IntegrityError:
        raise HTTPException(status_code=409, detail="Cannot delete delivery zone.")
    return {"msg": "Delivery zone deleted"}
