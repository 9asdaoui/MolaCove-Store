from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from app.api import deps
from app.crud import crud_tag
from app.schemas.tag import TagRead, TagCreate, TagUpdate
from app.db.models.admin import AdminUser

router = APIRouter()

@router.get("/", response_model=List[TagRead])
async def read_tags(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(deps.get_db),
    current_user: AdminUser = Depends(deps.get_current_admin_user)
):
    tags = await crud_tag.get_multi(db, skip=skip, limit=limit)
    return tags

@router.post("/", response_model=TagRead)
async def create_tag(
    tag_in: TagCreate,
    db: AsyncSession = Depends(deps.get_db),
    current_user: AdminUser = Depends(deps.get_current_admin_user)
):
    tag = await crud_tag.create(db, obj_in=tag_in)
    return tag

@router.get("/{id}", response_model=TagRead)
async def read_tag(
    id: int,
    db: AsyncSession = Depends(deps.get_db),
    current_user: AdminUser = Depends(deps.get_current_admin_user)
):
    tag = await crud_tag.get(db, id=id)
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    return tag

@router.patch("/{id}", response_model=TagRead)
async def update_tag(
    id: int,
    tag_in: TagUpdate,
    db: AsyncSession = Depends(deps.get_db),
    current_user: AdminUser = Depends(deps.get_current_admin_user)
):
    tag = await crud_tag.get(db, id=id)
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    tag = await crud_tag.update(db, db_obj=tag, obj_in=tag_in)
    return tag

@router.delete("/{id}")
async def delete_tag(
    id: int,
    db: AsyncSession = Depends(deps.get_db),
    current_user: AdminUser = Depends(deps.get_current_admin_user)
):
    try:
        success = await crud_tag.delete(db, id=id)
        if not success:
            raise HTTPException(status_code=404, detail="Tag not found")
    except IntegrityError:
        raise HTTPException(status_code=409, detail="Cannot delete tag because it has attached products.")
    return {"msg": "Tag deleted"}
