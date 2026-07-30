"""
test_admin_products.py — Admin product endpoint tests.

Covers: create, bad category_id (400), duplicate SKU (409),
soft-delete visibility, restore, M2M sync, attributes.
"""
import pytest
from decimal import Decimal
from httpx import AsyncClient
from fastapi import status
from sqlalchemy.ext.asyncio import AsyncSession


@pytest.mark.asyncio
async def test_create_product_success(
    async_client: AsyncClient,
    admin_token_headers: dict,
    db: AsyncSession,
):
    """Create a product with a valid category."""
    # First create a category
    cat_resp = await async_client.post(
        "/api/v1/admin/categories/",
        data={"name": "Test Cat Products"},
        headers=admin_token_headers,
    )
    assert cat_resp.status_code == status.HTTP_200_OK
    cat_id = cat_resp.json()["id"]

    resp = await async_client.post(
        "/api/v1/admin/products/",
        json={"name": "Widget Pro", "price": "29.99", "category_id": cat_id},
        headers=admin_token_headers,
    )
    assert resp.status_code == status.HTTP_201_CREATED
    data = resp.json()
    assert data["name"] == "Widget Pro"
    assert data["slug"] == "widget-pro"
    assert data["category"]["id"] == cat_id


@pytest.mark.asyncio
async def test_create_product_bad_category(
    async_client: AsyncClient,
    admin_token_headers: dict,
):
    """category_id that doesn't exist should 400."""
    resp = await async_client.post(
        "/api/v1/admin/products/",
        json={"name": "Bad Cat Product", "price": "10.00", "category_id": 999999},
        headers=admin_token_headers,
    )
    assert resp.status_code == status.HTTP_400_BAD_REQUEST
    assert "category_id" in resp.json()["detail"].lower()


@pytest.mark.asyncio
async def test_create_product_duplicate_sku(
    async_client: AsyncClient,
    admin_token_headers: dict,
):
    """Duplicate SKU should return 409 Conflict."""
    cat_resp = await async_client.post(
        "/api/v1/admin/categories/",
        data={"name": "SKU Test Cat"},
        headers=admin_token_headers,
    )
    cat_id = cat_resp.json()["id"]

    # First product with SKU
    resp1 = await async_client.post(
        "/api/v1/admin/products/",
        json={"name": "SKU Product 1", "price": "5.00", "category_id": cat_id, "sku": "DUPE-SKU-001"},
        headers=admin_token_headers,
    )
    assert resp1.status_code == status.HTTP_201_CREATED

    # Second product with same SKU
    resp2 = await async_client.post(
        "/api/v1/admin/products/",
        json={"name": "SKU Product 2", "price": "5.00", "category_id": cat_id, "sku": "DUPE-SKU-001"},
        headers=admin_token_headers,
    )
    assert resp2.status_code == status.HTTP_409_CONFLICT
    assert "sku" in resp2.json()["detail"].lower()


@pytest.mark.asyncio
async def test_soft_delete_hides_from_catalog_but_visible_admin(
    async_client: AsyncClient,
    admin_token_headers: dict,
):
    """Soft-deleted products vanish from public catalog but visible with include_deleted=true."""
    cat_resp = await async_client.post(
        "/api/v1/admin/categories/",
        data={"name": "Delete Test Cat"},
        headers=admin_token_headers,
    )
    cat_id = cat_resp.json()["id"]

    prod_resp = await async_client.post(
        "/api/v1/admin/products/",
        json={"name": "Soon Deleted Product", "price": "15.00", "category_id": cat_id},
        headers=admin_token_headers,
    )
    assert prod_resp.status_code == status.HTTP_201_CREATED
    prod_id = prod_resp.json()["id"]
    prod_slug = prod_resp.json()["slug"]

    # Confirm it's in catalog before delete
    catalog_resp = await async_client.get("/api/v1/catalog/products/")
    slugs = [p["slug"] for p in catalog_resp.json()]
    assert prod_slug in slugs

    # Soft delete
    del_resp = await async_client.delete(
        f"/api/v1/admin/products/{prod_id}",
        headers=admin_token_headers,
    )
    assert del_resp.status_code == status.HTTP_200_OK
    assert del_resp.json()["deleted_at"] is not None

    # Public catalog should NOT show it
    catalog_resp2 = await async_client.get("/api/v1/catalog/products/")
    slugs2 = [p["slug"] for p in catalog_resp2.json()]
    assert prod_slug not in slugs2

    # Admin list WITHOUT include_deleted should NOT show it
    admin_list = await async_client.get(
        "/api/v1/admin/products/",
        headers=admin_token_headers,
    )
    admin_slugs = [p["slug"] for p in admin_list.json()]
    assert prod_slug not in admin_slugs

    # Admin list WITH include_deleted=true SHOULD show it
    admin_list_del = await async_client.get(
        "/api/v1/admin/products/?include_deleted=true",
        headers=admin_token_headers,
    )
    admin_slugs_del = [p["slug"] for p in admin_list_del.json()]
    assert prod_slug in admin_slugs_del


@pytest.mark.asyncio
async def test_restore_product(
    async_client: AsyncClient,
    admin_token_headers: dict,
):
    """Restore brings a soft-deleted product back."""
    cat_resp = await async_client.post(
        "/api/v1/admin/categories/",
        data={"name": "Restore Cat"},
        headers=admin_token_headers,
    )
    cat_id = cat_resp.json()["id"]

    prod_resp = await async_client.post(
        "/api/v1/admin/products/",
        json={"name": "Restorable Product", "price": "50.00", "category_id": cat_id},
        headers=admin_token_headers,
    )
    prod_id = prod_resp.json()["id"]

    # Soft delete
    await async_client.delete(f"/api/v1/admin/products/{prod_id}", headers=admin_token_headers)

    # Restore
    restore_resp = await async_client.post(
        f"/api/v1/admin/products/{prod_id}/restore",
        headers=admin_token_headers,
    )
    assert restore_resp.status_code == status.HTTP_200_OK
    assert restore_resp.json()["deleted_at"] is None


@pytest.mark.asyncio
async def test_sync_sizes_colors_tags(
    async_client: AsyncClient,
    admin_token_headers: dict,
):
    """Test M2M relationship sync endpoints."""
    cat_resp = await async_client.post(
        "/api/v1/admin/categories/",
        data={"name": "M2M Test Cat"},
        headers=admin_token_headers,
    )
    cat_id = cat_resp.json()["id"]

    # Create size, color, tag
    size_resp = await async_client.post(
        "/api/v1/admin/sizes/", json={"label": "XL-Test"}, headers=admin_token_headers
    )
    size_id = size_resp.json()["id"]

    color_resp = await async_client.post(
        "/api/v1/admin/colors/", json={"name": "Navy-Test", "hex_code": "#001F5B"},
        headers=admin_token_headers,
    )
    color_id = color_resp.json()["id"]

    tag_resp = await async_client.post(
        "/api/v1/admin/tags/", json={"name": "featured-tag-test"}, headers=admin_token_headers
    )
    tag_id = tag_resp.json()["id"]

    prod_resp = await async_client.post(
        "/api/v1/admin/products/",
        json={"name": "M2M Product", "price": "99.00", "category_id": cat_id},
        headers=admin_token_headers,
    )
    prod_id = prod_resp.json()["id"]

    # Sync sizes
    r = await async_client.put(
        f"/api/v1/admin/products/{prod_id}/sizes",
        json={"ids": [size_id]},
        headers=admin_token_headers,
    )
    assert r.status_code == status.HTTP_204_NO_CONTENT

    # Sync colors
    r = await async_client.put(
        f"/api/v1/admin/products/{prod_id}/colors",
        json={"ids": [color_id]},
        headers=admin_token_headers,
    )
    assert r.status_code == status.HTTP_204_NO_CONTENT

    # Sync tags
    r = await async_client.put(
        f"/api/v1/admin/products/{prod_id}/tags",
        json={"ids": [tag_id]},
        headers=admin_token_headers,
    )
    assert r.status_code == status.HTTP_204_NO_CONTENT

    # Verify via product detail
    detail = await async_client.get(
        f"/api/v1/admin/products/{prod_id}",
        headers=admin_token_headers,
    )
    data = detail.json()
    assert any(s["id"] == size_id for s in data["sizes"])
    assert any(c["id"] == color_id for c in data["colors"])
    assert any(t["id"] == tag_id for t in data["tags"])


@pytest.mark.asyncio
async def test_attributes_crud(
    async_client: AsyncClient,
    admin_token_headers: dict,
):
    """Test adding, updating and deleting product attributes."""
    cat_resp = await async_client.post(
        "/api/v1/admin/categories/",
        data={"name": "Attr Test Cat"},
        headers=admin_token_headers,
    )
    cat_id = cat_resp.json()["id"]

    prod_resp = await async_client.post(
        "/api/v1/admin/products/",
        json={"name": "Attr Product", "price": "10.00", "category_id": cat_id},
        headers=admin_token_headers,
    )
    prod_id = prod_resp.json()["id"]

    # Add attribute
    attr_resp = await async_client.post(
        f"/api/v1/admin/products/{prod_id}/attributes",
        json={"label": "Material", "value": "Cotton", "display_order": 0},
        headers=admin_token_headers,
    )
    assert attr_resp.status_code == status.HTTP_201_CREATED
    attr_id = attr_resp.json()["id"]

    # Update attribute
    upd = await async_client.patch(
        f"/api/v1/admin/products/{prod_id}/attributes/{attr_id}",
        json={"value": "Silk"},
        headers=admin_token_headers,
    )
    assert upd.status_code == status.HTTP_200_OK
    assert upd.json()["value"] == "Silk"

    # Delete attribute
    del_resp = await async_client.delete(
        f"/api/v1/admin/products/{prod_id}/attributes/{attr_id}",
        headers=admin_token_headers,
    )
    assert del_resp.status_code == status.HTTP_204_NO_CONTENT


@pytest.mark.asyncio
async def test_admin_requires_auth(async_client: AsyncClient):
    """Admin product endpoints must reject unauthenticated requests."""
    resp = await async_client.get("/api/v1/admin/products/")
    assert resp.status_code == status.HTTP_401_UNAUTHORIZED
