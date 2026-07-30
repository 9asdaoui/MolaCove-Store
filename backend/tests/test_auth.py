import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import status
from datetime import datetime, timezone

from app.core.config import settings
from app.db.models.admin import AdminUser
from app.crud.crud_admin import get_by_email

@pytest.mark.asyncio
async def test_login_success(async_client: AsyncClient, db: AsyncSession, admin_user: AdminUser):
    response = await async_client.post(
        f"{settings.API_V1_STR}/auth/login",
        data={"username": admin_user.email, "password": "changeme123"}
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    
    # Check that last_login_at was updated
    await db.refresh(admin_user)
    assert admin_user.last_login_at is not None

@pytest.mark.asyncio
async def test_login_fail(async_client: AsyncClient):
    response = await async_client.post(
        f"{settings.API_V1_STR}/auth/login",
        data={"username": "wrong@example.com", "password": "wrongpassword"}
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST

@pytest.mark.asyncio
async def test_refresh_token(async_client: AsyncClient, admin_user: AdminUser):
    # First login
    login_response = await async_client.post(
        f"{settings.API_V1_STR}/auth/login",
        data={"username": admin_user.email, "password": "changeme123"}
    )
    refresh_token = login_response.json()["refresh_token"]
    
    # Then refresh
    refresh_response = await async_client.post(
        f"{settings.API_V1_STR}/auth/refresh",
        params={"refresh_token": refresh_token}
    )
    assert refresh_response.status_code == status.HTTP_200_OK
    assert "access_token" in refresh_response.json()

@pytest.mark.asyncio
async def test_logout(async_client: AsyncClient, admin_user: AdminUser):
    # First login
    login_response = await async_client.post(
        f"{settings.API_V1_STR}/auth/login",
        data={"username": admin_user.email, "password": "changeme123"}
    )
    access_token = login_response.json()["access_token"]
    refresh_token = login_response.json()["refresh_token"]
    
    # Logout
    logout_response = await async_client.post(
        f"{settings.API_V1_STR}/auth/logout",
        headers={"Authorization": f"Bearer {access_token}"},
        params={"refresh_token": refresh_token}
    )
    assert logout_response.status_code == status.HTTP_200_OK
    
    # Try refresh again, should fail
    refresh_response = await async_client.post(
        f"{settings.API_V1_STR}/auth/refresh",
        params={"refresh_token": refresh_token}
    )
    assert refresh_response.status_code == status.HTTP_401_UNAUTHORIZED
