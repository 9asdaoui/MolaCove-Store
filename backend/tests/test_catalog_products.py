"""
test_catalog_products.py — Public catalog product endpoint tests.

Covers: public access (no auth), active-only filtering, inquiry count increment.
"""
import pytest
from httpx import AsyncClient
from fastapi import status


async def _create_category(async_client, admin_token_headers, name):
    resp = await async_client.post(
        "/api/v1/admin/categories/",
        data={"name": name},
        headers=admin_token_headers,
    )
    assert resp.status_code == status.HTTP_200_OK
    return resp.json()["id"]


async def _create_product(async_client, admin_token_headers, name, cat_id, is_active=True):
    resp = await async_client.post(
        "/api/v1/admin/products/",
        json={"name": name, "price": "25.00", "category_id": cat_id, "is_active": is_active},
        headers=admin_token_headers,
    )
    assert resp.status_code == status.HTTP_201_CREATED
    return resp.json()


@pytest.mark.asyncio
async def test_catalog_list_public_no_auth(async_client: AsyncClient):
    """Public catalog list requires no auth."""
    resp = await async_client.get("/api/v1/catalog/products/")
    assert resp.status_code == status.HTTP_200_OK
    assert isinstance(resp.json(), list)


@pytest.mark.asyncio
async def test_catalog_never_leaks_inactive_products(
    async_client: AsyncClient,
    admin_token_headers: dict,
):
    """Inactive products must never appear in the public catalog."""
    cat_id = await _create_category(async_client, admin_token_headers, "Leak Test Cat")

    active_prod = await _create_product(async_client, admin_token_headers, "Active Prod", cat_id, is_active=True)
    inactive_prod = await _create_product(async_client, admin_token_headers, "Inactive Prod", cat_id, is_active=False)

    resp = await async_client.get("/api/v1/catalog/products/")
    slugs = [p["slug"] for p in resp.json()]

    assert active_prod["slug"] in slugs
    assert inactive_prod["slug"] not in slugs


@pytest.mark.asyncio
async def test_catalog_list_does_not_require_auth(async_client: AsyncClient):
    """Confirm catalog endpoints don't 401."""
    resp = await async_client.get("/api/v1/catalog/products/")
    assert resp.status_code != status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_catalog_product_detail_by_slug(
    async_client: AsyncClient,
    admin_token_headers: dict,
):
    """GET /catalog/products/{slug} returns full detail for active product."""
    cat_id = await _create_category(async_client, admin_token_headers, "Detail Test Cat")
    prod = await _create_product(async_client, admin_token_headers, "Detail Product", cat_id)

    resp = await async_client.get(f"/api/v1/catalog/products/{prod['slug']}")
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["slug"] == prod["slug"]
    assert data["name"] == "Detail Product"


@pytest.mark.asyncio
async def test_catalog_detail_increments_view_count(
    async_client: AsyncClient,
    admin_token_headers: dict,
):
    """Visiting a product detail page increments view_count."""
    cat_id = await _create_category(async_client, admin_token_headers, "View Count Cat")
    prod = await _create_product(async_client, admin_token_headers, "View Counter Product", cat_id)
    slug = prod["slug"]
    prod_id = prod["id"]

    initial_views = prod["view_count"]

    # Hit the catalog detail endpoint twice
    await async_client.get(f"/api/v1/catalog/products/{slug}")
    await async_client.get(f"/api/v1/catalog/products/{slug}")

    # Read via admin to get fresh count
    admin_detail = await async_client.get(
        f"/api/v1/admin/products/{prod_id}",
        headers=admin_token_headers,
    )
    assert admin_detail.json()["view_count"] == initial_views + 2


@pytest.mark.asyncio
async def test_catalog_detail_404_for_soft_deleted(
    async_client: AsyncClient,
    admin_token_headers: dict,
):
    """Soft-deleted products return 404 on the public catalog."""
    cat_id = await _create_category(async_client, admin_token_headers, "404 Deleted Cat")
    prod = await _create_product(async_client, admin_token_headers, "Will Be Deleted", cat_id)
    prod_id = prod["id"]
    slug = prod["slug"]

    await async_client.delete(f"/api/v1/admin/products/{prod_id}", headers=admin_token_headers)

    resp = await async_client.get(f"/api/v1/catalog/products/{slug}")
    assert resp.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio
async def test_inquiry_increments_count(
    async_client: AsyncClient,
    admin_token_headers: dict,
):
    """Inquiry endpoint increments inquiry_count and returns new count."""
    cat_id = await _create_category(async_client, admin_token_headers, "Inquiry Cat")
    prod = await _create_product(async_client, admin_token_headers, "Inquiry Product", cat_id)
    prod_id = prod["id"]

    initial_count = prod["inquiry_count"]

    # Fire inquiry
    resp = await async_client.post(f"/api/v1/catalog/products/{prod_id}/inquiry")
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["inquiry_count"] == initial_count + 1
    assert data["product_id"] == prod_id

    # Fire again
    resp2 = await async_client.post(f"/api/v1/catalog/products/{prod_id}/inquiry")
    assert resp2.json()["inquiry_count"] == initial_count + 2


@pytest.mark.asyncio
async def test_inquiry_404_for_inactive(
    async_client: AsyncClient,
    admin_token_headers: dict,
):
    """Inquiry on inactive product should 404."""
    cat_id = await _create_category(async_client, admin_token_headers, "Inactive Inquiry Cat")
    prod = await _create_product(
        async_client, admin_token_headers, "Inactive Inquiry Prod", cat_id, is_active=False
    )
    resp = await async_client.post(f"/api/v1/catalog/products/{prod['id']}/inquiry")
    assert resp.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio
async def test_catalog_filter_by_featured(
    async_client: AsyncClient,
    admin_token_headers: dict,
):
    """is_featured filter only returns featured products."""
    cat_id = await _create_category(async_client, admin_token_headers, "Featured Cat")
    featured = await _create_product(async_client, admin_token_headers, "Featured Prod", cat_id)
    # Mark as featured via update
    await async_client.patch(
        f"/api/v1/admin/products/{featured['id']}",
        json={"is_featured": True},
        headers=admin_token_headers,
    )

    normal = await _create_product(async_client, admin_token_headers, "Normal Prod", cat_id)

    resp = await async_client.get("/api/v1/catalog/products/?is_featured=true")
    slugs = [p["slug"] for p in resp.json()]
    assert featured["slug"] in slugs
    assert normal["slug"] not in slugs
