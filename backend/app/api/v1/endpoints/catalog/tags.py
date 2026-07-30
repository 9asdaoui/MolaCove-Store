from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.crud import crud_tag
from app.schemas.tag import TagRead

router = APIRouter()

@router.get("/", response_model=List[TagRead])
async def read_tags(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(deps.get_db)
):
    tags = await crud_tag.get_multi(db, skip=skip, limit=limit)
    return tags

@router.get("/{slug}", response_model=TagRead)
async def read_tag_by_slug(
    slug: str,
    db: AsyncSession = Depends(deps.get_db)
):
    tag = await crud_tag.get_by_slug(db, slug=slug)
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    return tag
