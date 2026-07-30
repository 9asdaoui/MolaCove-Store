"""
scripts/seed.py — Idempotent seed for Mola Cove backend.

Creates:
  1. admin_users row (from ADMIN_EMAIL / ADMIN_PASSWORD / ADMIN_NAME env vars)
  2. store_settings singleton row (id=1, from WHATSAPP_NUMBER env var)

Safe to run multiple times — uses INSERT … ON CONFLICT DO NOTHING logic.

Usage (inside Docker or locally with .env):
    python scripts/seed.py
"""

import os
import sys

# ── Make sure the backend/ directory is on the path when run as a script ──────
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

from passlib.context import CryptContext
from sqlalchemy import create_engine, select, text
from sqlalchemy.orm import Session

from app.db.base import Base  # noqa: F401 — registers all models
from app.db.models.admin import AdminUser, AdminRole
from app.db.models.store import StoreSetting

# ── Sync engine (psycopg2) — seed runs once, no need for async ───────────────
_raw_url = os.environ.get(
    "DATABASE_URL",
    "postgresql+asyncpg://molacove:changeme@localhost:5432/molacove_db",
)
# Swap asyncpg driver for psycopg2 so we can use a sync engine
SYNC_URL = _raw_url.replace("postgresql+asyncpg://", "postgresql+psycopg2://")

engine = create_engine(SYNC_URL, echo=False)

pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")


def seed_admin(session: Session) -> None:
    email = os.environ.get("ADMIN_EMAIL", "admin@molacove.com")
    password = os.environ.get("ADMIN_PASSWORD", "changeme123")
    full_name = os.environ.get("ADMIN_NAME", "Mola Cove Admin")

    existing = session.scalar(select(AdminUser).where(AdminUser.email == email))
    if existing:
        print(f"[seed] admin_users: already exists ({email}) — skipping.")
        return

    admin = AdminUser(
        email=email,
        password_hash=pwd_ctx.hash(password),
        full_name=full_name,
        role=AdminRole.owner,
        is_active=True,
    )
    session.add(admin)
    session.flush()
    print(f"[seed] admin_users: created '{full_name}' <{email}>.")


def seed_store(session: Session) -> None:
    whatsapp = os.environ.get("WHATSAPP_NUMBER", "212600000000")

    existing = session.get(StoreSetting, 1)
    if existing:
        print("[seed] store_settings: already exists (id=1) — skipping.")
        return

    store = StoreSetting(id=1, whatsapp_number=whatsapp)
    session.add(store)
    session.flush()
    print(f"[seed] store_settings: created singleton (whatsapp={whatsapp}).")


def main() -> None:
    print("[seed] Starting Mola Cove seed …")
    with Session(engine) as session:
        seed_admin(session)
        seed_store(session)
        session.commit()
    print("[seed] Done ✓")


if __name__ == "__main__":
    main()
