from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from app.api import deps
from app.crud import crud_category
from app.schemas.category import CategoryRead, CategoryCreate, CategoryUpdate
from app.db.models.admin import AdminUser

router = APIRouter()

@router.get("/", response_model=List[CategoryRead])
async def read_categories(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(deps.get_db),
    current_user: AdminUser = Depends(deps.get_current_admin_user)
):
    categories = await crud_category.get_multi(db, skip=skip, limit=limit)
    return categories

@router.post("/", response_model=CategoryRead)
async def create_category(
    name: str = Form(...),
    parent_id: Optional[int] = Form(None),
    description: Optional[str] = Form(None),
    display_order: int = Form(0),
    is_active: bool = Form(True),
    image: Optional[UploadFile] = File(None),
    db: AsyncSession = Depends(deps.get_db),
    current_user: AdminUser = Depends(deps.get_current_admin_user)
):
    obj_in = CategoryCreate(
        name=name,
        parent_id=parent_id,
        description=description,
        display_order=display_order,
        is_active=is_active
    )
    category = await crud_category.create(db, obj_in=obj_in, image=image)
    return category

@router.get("/{id}", response_model=CategoryRead)
async def read_category(
    id: int,
    db: AsyncSession = Depends(deps.get_db),
    current_user: AdminUser = Depends(deps.get_current_admin_user)
):
    category = await crud_category.get(db, id=id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category

@router.patch("/{id}", response_model=CategoryRead)
async def update_category(
    id: int,
    name: Optional[str] = Form(None),
    parent_id: Optional[int] = Form(None),
    description: Optional[str] = Form(None),
    display_order: Optional[int] = Form(None),
    is_active: Optional[bool] = Form(None),
    image: Optional[UploadFile] = File(None),
    db: AsyncSession = Depends(deps.get_db),
    current_user: AdminUser = Depends(deps.get_current_admin_user)
):
    category = await crud_category.get(db, id=id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
        
    obj_in = CategoryUpdate(
        name=name,
        parent_id=parent_id,
        description=description,
        display_order=display_order,
        is_active=is_active
    )
    category = await crud_category.update(db, db_obj=category, obj_in=obj_in, image=image)
    return category

@router.delete("/{id}")
async def delete_category(
    id: int,
    db: AsyncSession = Depends(deps.get_db),
    current_user: AdminUser = Depends(deps.get_current_admin_user)
):
    try:
        success = await crud_category.delete(db, id=id)
        if not success:
            raise HTTPException(status_code=404, detail="Category not found")
    except IntegrityError:
        raise HTTPException(status_code=409, detail="Cannot delete category because it has attached products or subcategories.")
    return {"msg": "Category deleted"}
