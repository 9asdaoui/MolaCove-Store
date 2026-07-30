import pytest
from httpx import AsyncClient
from fastapi import status
from app.core.config import settings

@pytest.mark.asyncio
async def test_create_category(async_client: AsyncClient, admin_token_headers: dict):
    response = await async_client.post(
        f"{settings.API_V1_STR}/admin/categories/",
        data={"name": "Test Category"},
        headers=admin_token_headers
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["name"] == "Test Category"
    assert data["slug"] == "test-category"

@pytest.mark.asyncio
async def test_read_categories_public(async_client: AsyncClient):
    # Public catalog endpoint, no auth required
    response = await async_client.get(f"{settings.API_V1_STR}/catalog/categories/")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert isinstance(data, list)
    
@pytest.mark.asyncio
async def test_read_category_unauthorized_admin(async_client: AsyncClient):
    # Admin endpoint requires auth
    response = await async_client.get(f"{settings.API_V1_STR}/admin/categories/")
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
