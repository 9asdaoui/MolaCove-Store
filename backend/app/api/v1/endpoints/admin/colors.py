from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from app.api import deps
from app.crud import crud_color
from app.schemas.color import ColorRead, ColorCreate, ColorUpdate
from app.db.models.admin import AdminUser

router = APIRouter()

@router.get("/", response_model=List[ColorRead])
async def read_colors(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(deps.get_db),
    current_user: AdminUser = Depends(deps.get_current_admin_user)
):
    colors = await crud_color.get_multi(db, skip=skip, limit=limit)
    return colors

@router.post("/", response_model=ColorRead)
async def create_color(
    color_in: ColorCreate,
    db: AsyncSession = Depends(deps.get_db),
    current_user: AdminUser = Depends(deps.get_current_admin_user)
):
    color = await crud_color.create(db, obj_in=color_in)
    return color

@router.get("/{id}", response_model=ColorRead)
async def read_color(
    id: int,
    db: AsyncSession = Depends(deps.get_db),
    current_user: AdminUser = Depends(deps.get_current_admin_user)
):
    color = await crud_color.get(db, id=id)
    if not color:
        raise HTTPException(status_code=404, detail="Color not found")
    return color

@router.patch("/{id}", response_model=ColorRead)
async def update_color(
    id: int,
    color_in: ColorUpdate,
    db: AsyncSession = Depends(deps.get_db),
    current_user: AdminUser = Depends(deps.get_current_admin_user)
):
    color = await crud_color.get(db, id=id)
    if not color:
        raise HTTPException(status_code=404, detail="Color not found")
    color = await crud_color.update(db, db_obj=color, obj_in=color_in)
    return color

@router.delete("/{id}")
async def delete_color(
    id: int,
    db: AsyncSession = Depends(deps.get_db),
    current_user: AdminUser = Depends(deps.get_current_admin_user)
):
    try:
        success = await crud_color.delete(db, id=id)
        if not success:
            raise HTTPException(status_code=404, detail="Color not found")
    except IntegrityError:
        raise HTTPException(status_code=409, detail="Cannot delete color because it is attached to products.")
    return {"msg": "Color deleted"}
