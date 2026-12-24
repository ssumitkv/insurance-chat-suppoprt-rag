from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.exceptions import ConflictError, ForbiddenError, UnauthorizedError
from app.core.security import create_access_token, hash_password, verify_password
from app.models.tenant import Tenant
from app.models.user import User


async def authenticate_user(session: AsyncSession, email: str, password: str) -> tuple[User, str]:
    normalized_email = email.strip().lower()
    result = await session.execute(
        select(User).where(User.email == normalized_email, User.status == "ACTIVE")
    )
    user = result.scalar_one_or_none()
    if user is None or not verify_password(password, user.password_hash):
        raise UnauthorizedError("Invalid email or password", code="INVALID_CREDENTIALS")

    token = create_access_token(subject=user.id, tenant_id=user.tenant_id, role=user.role)
    return user, token


async def register_customer(
    session: AsyncSession, email: str, password: str, full_name: str
) -> tuple[User, str]:
    settings = get_settings()
    if not settings.is_development:
        raise ForbiddenError(
            "Self-registration is disabled outside development mode", code="REGISTRATION_DISABLED"
        )

    normalized_email = email.strip().lower()
    existing = await session.execute(select(User).where(User.email == normalized_email))
    if existing.scalar_one_or_none() is not None:
        raise ConflictError("An account with this email already exists", code="EMAIL_EXISTS")

    tenant_res = await session.execute(select(Tenant).where(Tenant.status == "ACTIVE").limit(1))
    tenant = tenant_res.scalar_one_or_none()
    if tenant is None:
        tenant = Tenant(name="InsureAI Demo Tenant", status="ACTIVE")
        session.add(tenant)
        await session.flush()

    user = User(
        tenant_id=tenant.id,
        email=normalized_email,
        password_hash=hash_password(password),
        full_name=full_name.strip(),
        role="CUSTOMER",
        status="ACTIVE",
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)

    token = create_access_token(subject=user.id, tenant_id=user.tenant_id, role=user.role)
    return user, token
