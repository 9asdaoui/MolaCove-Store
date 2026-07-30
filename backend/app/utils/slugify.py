import re
import unicodedata
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

def slugify(value: str) -> str:
    """
    Normalizes string, converts to lowercase, removes non-alpha characters,
    and converts spaces to hyphens.
    """
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    value = re.sub(r"[^\w\s-]", "", value.lower())
    return re.sub(r"[-\s]+", "-", value).strip("-_")

async def ensure_unique_slug(db: AsyncSession, model, base_slug: str) -> str:
    """
    Appends a counter to the slug if it already exists in the database.
    Assumes the model has a 'slug' attribute.
    """
    slug = base_slug
    counter = 1
    while True:
        # Check if slug exists
        stmt = select(model.id).where(model.slug == slug)
        result = await db.execute(stmt)
        if result.scalar_one_or_none() is None:
            break
        slug = f"{base_slug}-{counter}"
        counter += 1
    return slug
