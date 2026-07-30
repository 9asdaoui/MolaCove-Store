"""
test_product_images.py — Product image management tests.

Uses in-memory BytesIO images to avoid needing actual files.
Covers: auto-primary on first upload, primary promotion on deletion,
primary transfer when set_primary called.
"""
import io
import pytest
from httpx import AsyncClient
from fastapi import status
from PIL import Image


def _make_fake_image(width=100, height=100) -> bytes:
    """Generate a minimal JPEG in memory."""
    img = Image.new("RGB", (width, height), color=(128, 64, 32))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    buf.seek(0)
    return buf.read()


async def _create_category(async_client, admin_token_headers, name):
    resp = await async_client.post(
        "/api/v1/admin/categories/",
        data={"name": name},
        headers=admin_token_headers,
    )
    return resp.json()["id"]


async def _create_product(async_client, admin_token_headers, name, cat_id):
    resp = await async_client.post(
        "/api/v1/admin/products/",
        json={"name": name, "price": "10.00", "category_id": cat_id},
        headers=admin_token_headers,
    )
    assert resp.status_code == status.HTTP_201_CREATED
    return resp.json()


async def _upload_image(async_client, admin_token_headers, prod_id) -> dict:
    img_bytes = _make_fake_image()
    resp = await async_client.post(
        f"/api/v1/admin/products/{prod_id}/images",
        files={"file": ("test.jpg", img_bytes, "image/jpeg")},
        headers=admin_token_headers,
    )
    assert resp.status_code == status.HTTP_201_CREATED, resp.text
    return resp.json()


@pytest.mark.asyncio
async def test_first_image_is_auto_primary(
    async_client: AsyncClient,
    admin_token_headers: dict,
):
    """The first uploaded image must automatically be set as primary."""
    cat_id = await _create_category(async_client, admin_token_headers, "Auto Primary Cat")
    prod = await _create_product(async_client, admin_token_headers, "Auto Primary Prod", cat_id)
    prod_id = prod["id"]

    img = await _upload_image(async_client, admin_token_headers, prod_id)
    assert img["is_primary"] is True


@pytest.mark.asyncio
async def test_second_image_is_not_primary(
    async_client: AsyncClient,
    admin_token_headers: dict,
):
    """Subsequent images are not auto-primary."""
    cat_id = await _create_category(async_client, admin_token_headers, "Second Img Cat")
    prod = await _create_product(async_client, admin_token_headers, "Second Img Prod", cat_id)
    prod_id = prod["id"]

    img1 = await _upload_image(async_client, admin_token_headers, prod_id)
    img2 = await _upload_image(async_client, admin_token_headers, prod_id)

    assert img1["is_primary"] is True
    assert img2["is_primary"] is False


@pytest.mark.asyncio
async def test_deleting_primary_promotes_next(
    async_client: AsyncClient,
    admin_token_headers: dict,
):
    """
    Deleting the primary image promotes the next image (by display_order) to primary.
    """
    cat_id = await _create_category(async_client, admin_token_headers, "Promote Cat")
    prod = await _create_product(async_client, admin_token_headers, "Promote Prod", cat_id)
    prod_id = prod["id"]

    img1 = await _upload_image(async_client, admin_token_headers, prod_id)  # primary
    img2 = await _upload_image(async_client, admin_token_headers, prod_id)  # not primary

    assert img1["is_primary"] is True
    assert img2["is_primary"] is False

    # Delete primary image
    del_resp = await async_client.delete(
        f"/api/v1/admin/products/{prod_id}/images/{img1['id']}",
        headers=admin_token_headers,
    )
    assert del_resp.status_code == status.HTTP_204_NO_CONTENT

    # img2 should now be primary — verify via product detail
    detail_resp = await async_client.get(
        f"/api/v1/admin/products/{prod_id}",
        headers=admin_token_headers,
    )
    images = detail_resp.json()["images"]
    assert len(images) == 1
    assert images[0]["id"] == img2["id"]
    assert images[0]["is_primary"] is True


@pytest.mark.asyncio
async def test_deleting_last_image_leaves_no_primary(
    async_client: AsyncClient,
    admin_token_headers: dict,
):
    """Deleting the only image leaves the product with no images and no primary."""
    cat_id = await _create_category(async_client, admin_token_headers, "Last Img Cat")
    prod = await _create_product(async_client, admin_token_headers, "Last Img Prod", cat_id)
    prod_id = prod["id"]

    img = await _upload_image(async_client, admin_token_headers, prod_id)
    assert img["is_primary"] is True

    del_resp = await async_client.delete(
        f"/api/v1/admin/products/{prod_id}/images/{img['id']}",
        headers=admin_token_headers,
    )
    assert del_resp.status_code == status.HTTP_204_NO_CONTENT

    detail_resp = await async_client.get(
        f"/api/v1/admin/products/{prod_id}",
        headers=admin_token_headers,
    )
    assert detail_resp.json()["images"] == []


@pytest.mark.asyncio
async def test_set_primary_transfers_flag(
    async_client: AsyncClient,
    admin_token_headers: dict,
):
    """PATCH image with is_primary=True transfers primary flag correctly."""
    cat_id = await _create_category(async_client, admin_token_headers, "Transfer Primary Cat")
    prod = await _create_product(async_client, admin_token_headers, "Transfer Primary Prod", cat_id)
    prod_id = prod["id"]

    img1 = await _upload_image(async_client, admin_token_headers, prod_id)  # primary
    img2 = await _upload_image(async_client, admin_token_headers, prod_id)  # not primary

    assert img1["is_primary"] is True
    assert img2["is_primary"] is False

    # Make img2 primary
    patch_resp = await async_client.patch(
        f"/api/v1/admin/products/{prod_id}/images/{img2['id']}",
        json={"is_primary": True},
        headers=admin_token_headers,
    )
    assert patch_resp.status_code == status.HTTP_200_OK
    assert patch_resp.json()["is_primary"] is True

    # img1 should no longer be primary
    detail_resp = await async_client.get(
        f"/api/v1/admin/products/{prod_id}",
        headers=admin_token_headers,
    )
    images = {img["id"]: img for img in detail_resp.json()["images"]}
    assert images[img1["id"]]["is_primary"] is False
    assert images[img2["id"]]["is_primary"] is True
