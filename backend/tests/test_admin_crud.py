import pytest
from httpx import AsyncClient
from fastapi import status
from app.core.config import settings

@pytest.mark.asyncio
async def test_tag_crud(async_client: AsyncClient, admin_token_headers: dict):
    # Create
    response = await async_client.post(
        f"{settings.API_V1_STR}/admin/tags/",
        json={"name": "Test Tag"},
        headers=admin_token_headers
    )
    assert response.status_code == status.HTTP_200_OK
    tag_id = response.json()["id"]
    
    # Read
    response = await async_client.get(
        f"{settings.API_V1_STR}/admin/tags/{tag_id}",
        headers=admin_token_headers
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["name"] == "Test Tag"
    
    # Update
    response = await async_client.patch(
        f"{settings.API_V1_STR}/admin/tags/{tag_id}",
        json={"name": "Updated Tag"},
        headers=admin_token_headers
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["name"] == "Updated Tag"
    
    # Delete
    response = await async_client.delete(
        f"{settings.API_V1_STR}/admin/tags/{tag_id}",
        headers=admin_token_headers
    )
    assert response.status_code == status.HTTP_200_OK
    
    # Verify deletion
    response = await async_client.get(
        f"{settings.API_V1_STR}/admin/tags/{tag_id}",
        headers=admin_token_headers
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND

@pytest.mark.asyncio
async def test_size_crud(async_client: AsyncClient, admin_token_headers: dict):
    response = await async_client.post(
        f"{settings.API_V1_STR}/admin/sizes/",
        json={"label": "M"},
        headers=admin_token_headers
    )
    assert response.status_code == status.HTTP_200_OK

@pytest.mark.asyncio
async def test_store_settings_singleton(async_client: AsyncClient, admin_token_headers: dict):
    # Test public access to catalog store settings
    response = await async_client.get(f"{settings.API_V1_STR}/catalog/store-settings/")
    assert response.status_code == status.HTTP_200_OK
    
    # Update via admin
    response = await async_client.patch(
        f"{settings.API_V1_STR}/admin/store-settings/",
        data={"store_name": "Updated Mola Cove"},
        headers=admin_token_headers
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["store_name"] == "Updated Mola Cove"
