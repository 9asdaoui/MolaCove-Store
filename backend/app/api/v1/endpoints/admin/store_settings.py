from typing import Optional
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
import json

from app.api import deps
from app.crud import crud_store_settings
from app.schemas.store_settings import StoreSettingsRead, StoreSettingsUpdate
from app.db.models.admin import AdminUser

router = APIRouter()

@router.get("/", response_model=StoreSettingsRead)
async def read_store_settings(
    db: AsyncSession = Depends(deps.get_db),
    current_user: AdminUser = Depends(deps.get_current_admin_user)
):
    settings = await crud_store_settings.get(db)
    if not settings:
        raise HTTPException(status_code=404, detail="Store settings not found")
    return settings

@router.patch("/", response_model=StoreSettingsRead)
async def update_store_settings(
    store_name: Optional[str] = Form(None),
    tagline: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    whatsapp_number: Optional[str] = Form(None),
    whatsapp_message_template: Optional[str] = Form(None),
    instagram_handle: Optional[str] = Form(None),
    instagram_url: Optional[str] = Form(None),
    facebook_url: Optional[str] = Form(None),
    tiktok_url: Optional[str] = Form(None),
    address_text: Optional[str] = Form(None),
    city: Optional[str] = Form(None),
    latitude: Optional[Decimal] = Form(None),
    longitude: Optional[Decimal] = Form(None),
    google_maps_url: Optional[str] = Form(None),
    delivery_policy_text: Optional[str] = Form(None),
    delivery_fee_default: Optional[Decimal] = Form(None),
    free_delivery_threshold: Optional[Decimal] = Form(None),
    currency_code: Optional[str] = Form(None),
    opening_hours_json: Optional[str] = Form(None),
    logo: Optional[UploadFile] = File(None),
    cover: Optional[UploadFile] = File(None),
    db: AsyncSession = Depends(deps.get_db),
    current_user: AdminUser = Depends(deps.get_current_admin_user)
):
    settings_db = await crud_store_settings.get(db)
    if not settings_db:
        raise HTTPException(status_code=404, detail="Store settings not found")
        
    opening_hours = None
    if opening_hours_json:
        try:
            opening_hours = json.loads(opening_hours_json)
        except json.JSONDecodeError:
            raise HTTPException(status_code=400, detail="Invalid opening_hours_json format")
            
    obj_in = StoreSettingsUpdate(
        store_name=store_name,
        tagline=tagline,
        description=description,
        whatsapp_number=whatsapp_number,
        whatsapp_message_template=whatsapp_message_template,
        instagram_handle=instagram_handle,
        instagram_url=instagram_url,
        facebook_url=facebook_url,
        tiktok_url=tiktok_url,
        address_text=address_text,
        city=city,
        latitude=latitude,
        longitude=longitude,
        google_maps_url=google_maps_url,
        delivery_policy_text=delivery_policy_text,
        delivery_fee_default=delivery_fee_default,
        free_delivery_threshold=free_delivery_threshold,
        currency_code=currency_code,
        opening_hours=opening_hours,
    )
    
    updated_settings = await crud_store_settings.update(
        db, db_obj=settings_db, obj_in=obj_in, logo=logo, cover=cover
    )
    return updated_settings
