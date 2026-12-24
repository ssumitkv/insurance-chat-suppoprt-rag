from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.conversation import Conversation
from app.models.feedback import MessageFeedback
from app.models.message import Message


async def upsert_message_feedback(
    session: AsyncSession,
    *,
    message_id: UUID,
    tenant_id: UUID,
    user_id: UUID,
    rating: str,
    comment: str | None = None,
) -> MessageFeedback:
    stmt = (
        select(Message)
        .join(Conversation, Message.conversation_id == Conversation.id)
        .where(
            Message.id == message_id,
            Conversation.tenant_id == tenant_id,
            Conversation.user_id == user_id,
        )
    )
    msg = (await session.execute(stmt)).scalar_one_or_none()
    if msg is None:
        raise NotFoundError("Message not found", code="MESSAGE_NOT_FOUND")

    existing = (
        await session.execute(
            select(MessageFeedback).where(
                MessageFeedback.message_id == message_id,
                MessageFeedback.user_id == user_id,
            )
        )
    ).scalar_one_or_none()
    if existing is not None:
        existing.rating = rating
        existing.comment = comment
        await session.commit()
        await session.refresh(existing)
        return existing

    fb = MessageFeedback(
        message_id=message_id,
        user_id=user_id,
        rating=rating,
        comment=comment,
    )
    session.add(fb)
    await session.commit()
    await session.refresh(fb)
    return fb
