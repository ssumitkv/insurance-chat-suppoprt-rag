from typing import Annotated
from uuid import UUID

import jwt
from fastapi import Depends, Header
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.security import decode_access_token
from app.db.session import get_db_session
from app.models.user import User
from app.providers.embeddings import EmbeddingProvider, get_embedding_provider
from app.providers.llm import LLMProvider, get_llm_provider
from app.providers.storage import StorageProvider, get_storage_provider

DBSession = Annotated[AsyncSession, Depends(get_db_session)]


async def get_current_user(
    session: DBSession,
    authorization: Annotated[str | None, Header()] = None,
) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise UnauthorizedError("Missing or invalid authorization header", code="MISSING_TOKEN")

    token = authorization.removeprefix("Bearer ").strip()
    try:
        payload = decode_access_token(token)
        user_id = UUID(str(payload["sub"]))
        tenant_id = UUID(str(payload["tenant_id"]))
    except (jwt.PyJWTError, KeyError, ValueError) as exc:
        raise UnauthorizedError("Invalid or expired access token", code="INVALID_TOKEN") from exc

    result = await session.execute(
        select(User).where(
            User.id == user_id,
            User.tenant_id == tenant_id,
            User.status == "ACTIVE",
        )
    )
    user = result.scalar_one_or_none()
    if user is None:
        raise UnauthorizedError("User account not found or inactive", code="INVALID_USER")
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


async def require_admin(user: CurrentUser) -> User:
    if user.role != "ADMIN":
        raise ForbiddenError("Administrator privileges required", code="ADMIN_REQUIRED")
    return user


AdminUser = Annotated[User, Depends(require_admin)]


def provide_storage() -> StorageProvider:
    return get_storage_provider()


def provide_llm() -> LLMProvider:
    return get_llm_provider()


def provide_embeddings() -> EmbeddingProvider:
    return get_embedding_provider()
