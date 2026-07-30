from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.crud import crud_category
from app.schemas.category import CategoryRead

router = APIRouter()

@router.get("/", response_model=List[CategoryRead])
async def read_categories(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(deps.get_db)
):
    categories = await crud_category.get_multi(db, skip=skip, limit=limit, active_only=True)
    return categories

@router.get("/{slug}", response_model=CategoryRead)
async def read_category_by_slug(
    slug: str,
    db: AsyncSession = Depends(deps.get_db)
):
    category = await crud_category.get_by_slug(db, slug=slug)
    if not category or not category.is_active:
        raise HTTPException(status_code=404, detail="Category not found")
    return category
