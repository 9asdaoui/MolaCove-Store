from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.crud import crud_color
from app.schemas.color import ColorRead

router = APIRouter()

@router.get("/", response_model=List[ColorRead])
async def read_colors(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(deps.get_db)
):
    colors = await crud_color.get_multi(db, skip=skip, limit=limit)
    return colors
