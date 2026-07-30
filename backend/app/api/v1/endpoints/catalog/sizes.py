from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.crud import crud_size
from app.schemas.size import SizeRead

router = APIRouter()

@router.get("/", response_model=List[SizeRead])
async def read_sizes(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(deps.get_db)
):
    sizes = await crud_size.get_multi(db, skip=skip, limit=limit)
    return sizes
