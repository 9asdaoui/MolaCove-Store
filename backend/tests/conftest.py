import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.db.base_class import Base
from app.api.deps import get_db
from app.core import security
from app.db.models.admin import AdminUser

from sqlalchemy.pool import NullPool

# Use postgres test db
SQLALCHEMY_DATABASE_URL = "postgresql+asyncpg://molacove:changeme@db:5432/molacove_test_db"

engine = create_async_engine(
    SQLALCHEMY_DATABASE_URL,
    poolclass=NullPool,
)
TestingSessionLocal = sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)

async def override_get_db():
    async with TestingSessionLocal() as session:
        yield session

app.dependency_overrides[get_db] = override_get_db

from app.db.models.store import StoreSetting

@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Seed singleton StoreSetting
    async with TestingSessionLocal() as session:
        setting = StoreSetting(
            id=1,
            store_name="Mola Cove",
            whatsapp_number="+1234567890",
            whatsapp_message_template="Hello",
            currency_code="USD"
        )
        session.add(setting)
        await session.commit()
        
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

@pytest_asyncio.fixture
async def db():
    async with TestingSessionLocal() as session:
        yield session

@pytest_asyncio.fixture
async def async_client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client

@pytest_asyncio.fixture
async def admin_user(db: AsyncSession):
    # Create test admin
    email = "testadmin@example.com"
    password = "changeme123"
    
    # Check if exists
    from sqlalchemy import select
    result = await db.execute(select(AdminUser).where(AdminUser.email == email))
    user = result.scalar_one_or_none()
    
    if not user:
        user = AdminUser(
            email=email,
            password_hash=security.get_password_hash(password),
            full_name="Test Admin",
            is_active=True,
            role="owner"
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
    
    return user

@pytest_asyncio.fixture
async def admin_token_headers(async_client: AsyncClient, admin_user: AdminUser):
    response = await async_client.post(
        "/api/v1/auth/login",
        data={"username": admin_user.email, "password": "changeme123"}
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
