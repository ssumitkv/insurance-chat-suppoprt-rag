"""Idempotent development database seed script.

Creates a default demo tenant and dev-only ADMIN and CUSTOMER accounts.
Never use these credentials in production.
"""

import asyncio
import logging

from sqlalchemy import select

from app.core.config import get_settings
from app.core.security import hash_password
from app.db.session import AsyncSessionLocal
from app.models.tenant import Tenant
from app.models.user import User

logger = logging.getLogger(__name__)

DEMO_TENANT_NAME = "InsureAI Demo Insurance Co."
DEMO_ADMIN_EMAIL = "admin@insureai.local"
DEMO_ADMIN_PASSWORD = "AdminPass123!"
DEMO_CUSTOMER_EMAIL = "customer@insureai.local"
DEMO_CUSTOMER_PASSWORD = "CustomerPass123!"


async def seed() -> None:
    settings = get_settings()
    if settings.app_env == "production":
        raise RuntimeError("Refusing to seed development demo credentials in production!")

    async with AsyncSessionLocal() as session:
        tenant = (
            await session.execute(select(Tenant).where(Tenant.name == DEMO_TENANT_NAME))
        ).scalar_one_or_none()
        if tenant is None:
            tenant = Tenant(name=DEMO_TENANT_NAME, status="ACTIVE")
            session.add(tenant)
            await session.flush()
            print(f"Created tenant: {tenant.name} ({tenant.id})")
        else:
            print(f"Tenant already exists: {tenant.name} ({tenant.id})")

        for email, password, full_name, role in [
            (DEMO_ADMIN_EMAIL, DEMO_ADMIN_PASSWORD, "InsureAI Admin", "ADMIN"),
            (DEMO_CUSTOMER_EMAIL, DEMO_CUSTOMER_PASSWORD, "Demo Customer", "CUSTOMER"),
        ]:
            existing = (
                await session.execute(
                    select(User).where(User.tenant_id == tenant.id, User.email == email)
                )
            ).scalar_one_or_none()
            if existing is None:
                user = User(
                    tenant_id=tenant.id,
                    email=email,
                    password_hash=hash_password(password),
                    full_name=full_name,
                    role=role,
                    status="ACTIVE",
                )
                session.add(user)
                print(f"Created {role} user: {email}")
            else:
                print(f"User already exists: {email}")

        await session.commit()
    print("Seed completed successfully.")


if __name__ == "__main__":
    asyncio.run(seed())
