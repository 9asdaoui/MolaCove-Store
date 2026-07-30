from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import UploadFile

from app.db.models.store import StoreSetting
from app.schemas.store_settings import StoreSettingsUpdate
from app.services.image_processing import process_and_save_image, delete_image_files

async def get(db: AsyncSession) -> Optional[StoreSetting]:
    # Singleton has id = 1
    return await db.get(StoreSetting, 1)

async def update(
    db: AsyncSession, 
    db_obj: StoreSetting, 
    obj_in: StoreSettingsUpdate, 
    logo: Optional[UploadFile] = None,
    cover: Optional[UploadFile] = None
) -> StoreSetting:
    update_data = obj_in.model_dump(exclude_unset=True, exclude_none=True)
    for field, value in update_data.items():
        setattr(db_obj, field, value)
        
    if logo:
        old_logo = db_obj.logo_path
        results = process_and_save_image(logo, "store", db_obj.id, ["original"])
        db_obj.logo_path = results.get("original", {}).get("path")
        if old_logo:
            delete_image_files([old_logo])
            
    if cover:
        old_cover = db_obj.cover_path
        results = process_and_save_image(cover, "store", db_obj.id, ["original"])
        db_obj.cover_path = results.get("original", {}).get("path")
        if old_cover:
            delete_image_files([old_cover])
            
    db.add(db_obj)
    await db.commit()
    await db.refresh(db_obj)
    return db_obj
