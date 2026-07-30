from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from app.api import deps
from app.crud import crud_size
from app.schemas.size import SizeRead, SizeCreate, SizeUpdate
from app.db.models.admin import AdminUser

router = APIRouter()

@router.get("/", response_model=List[SizeRead])
async def read_sizes(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(deps.get_db),
    current_user: AdminUser = Depends(deps.get_current_admin_user)
):
    sizes = await crud_size.get_multi(db, skip=skip, limit=limit)
    return sizes

@router.post("/", response_model=SizeRead)
async def create_size(
    size_in: SizeCreate,
    db: AsyncSession = Depends(deps.get_db),
    current_user: AdminUser = Depends(deps.get_current_admin_user)
):
    size = await crud_size.create(db, obj_in=size_in)
    return size

@router.get("/{id}", response_model=SizeRead)
async def read_size(
    id: int,
    db: AsyncSession = Depends(deps.get_db),
    current_user: AdminUser = Depends(deps.get_current_admin_user)
):
    size = await crud_size.get(db, id=id)
    if not size:
        raise HTTPException(status_code=404, detail="Size not found")
    return size

@router.patch("/{id}", response_model=SizeRead)
async def update_size(
    id: int,
    size_in: SizeUpdate,
    db: AsyncSession = Depends(deps.get_db),
    current_user: AdminUser = Depends(deps.get_current_admin_user)
):
    size = await crud_size.get(db, id=id)
    if not size:
        raise HTTPException(status_code=404, detail="Size not found")
    size = await crud_size.update(db, db_obj=size, obj_in=size_in)
    return size

@router.delete("/{id}")
async def delete_size(
    id: int,
    db: AsyncSession = Depends(deps.get_db),
    current_user: AdminUser = Depends(deps.get_current_admin_user)
):
    try:
        success = await crud_size.delete(db, id=id)
        if not success:
            raise HTTPException(status_code=404, detail="Size not found")
    except IntegrityError:
        raise HTTPException(status_code=409, detail="Cannot delete size because it is attached to products.")
    return {"msg": "Size deleted"}
