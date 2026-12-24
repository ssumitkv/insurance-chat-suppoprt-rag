from uuid import UUID

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.exceptions import NotFoundError
from app.models.conversation import Conversation
from app.models.document import Document
from app.models.feedback import MessageFeedback
from app.models.message import Message, MessageSource
from app.schemas import MessageResponse, MessageSourceResponse


def derive_title(question: str) -> str:
    cleaned = " ".join(question.strip().split())
    if len(cleaned) <= 60:
        return cleaned or "New conversation"
    return cleaned[:57].rstrip() + "..."


async def get_conversation_for_user(
    session: AsyncSession,
    *,
    conversation_id: UUID,
    tenant_id: UUID,
    user_id: UUID,
) -> Conversation:
    stmt = select(Conversation).where(
        Conversation.id == conversation_id,
        Conversation.tenant_id == tenant_id,
        Conversation.user_id == user_id,
    )
    conv = (await session.execute(stmt)).scalar_one_or_none()
    if conv is None:
        raise NotFoundError("Conversation not found", code="CONVERSATION_NOT_FOUND")
    return conv


async def load_chat_history(
    session: AsyncSession, conversation_id: UUID, limit: int | None = None
) -> list[BaseMessage]:
    max_msgs = limit or get_settings().chat_history_limit
    stmt = (
        select(Message)
        .where(Message.conversation_id == conversation_id, Message.status == "COMPLETED")
        .order_by(Message.created_at.desc())
        .limit(max_msgs)
    )
    rows = list((await session.execute(stmt)).scalars().all())
    rows.reverse()

    history: list[BaseMessage] = []
    for msg in rows:
        if msg.role == "USER":
            history.append(HumanMessage(content=msg.content))
        elif msg.role == "ASSISTANT":
            history.append(AIMessage(content=msg.content))
    return history


async def list_messages_with_sources(
    session: AsyncSession, conversation_id: UUID, user_id: UUID
) -> list[MessageResponse]:
    messages = list(
        (
            await session.execute(
                select(Message)
                .where(Message.conversation_id == conversation_id)
                .order_by(Message.created_at.asc())
            )
        )
        .scalars()
        .all()
    )
    if not messages:
        return []

    msg_ids = [m.id for m in messages]
    source_rows = (
        await session.execute(
            select(MessageSource, Document.name)
            .join(Document, MessageSource.document_id == Document.id)
            .where(MessageSource.message_id.in_(msg_ids))
            .order_by(MessageSource.source_id.asc())
        )
    ).all()
    sources_by_msg: dict[UUID, list[MessageSourceResponse]] = {}
    for src, doc_name in source_rows:
        sources_by_msg.setdefault(src.message_id, []).append(
            MessageSourceResponse(
                source_id=src.source_id,
                document_id=src.document_id,
                document_name=doc_name,
                chunk_id=src.chunk_id,
                page_number=src.page_number,
                section_title=src.section_title,
                relevance_score=src.relevance_score,
            )
        )

    fb_rows = (
        await session.execute(
            select(MessageFeedback.message_id, MessageFeedback.rating).where(
                MessageFeedback.message_id.in_(msg_ids),
                MessageFeedback.user_id == user_id,
            )
        )
    ).all()
    fb_by_msg = {row[0]: row[1] for row in fb_rows}

    return [
        MessageResponse(
            id=m.id,
            conversation_id=m.conversation_id,
            role=m.role,
            content=m.content,
            status=m.status,
            model_name=m.model_name,
            retrieval_latency_ms=m.retrieval_latency_ms,
            generation_latency_ms=m.generation_latency_ms,
            sources=sources_by_msg.get(m.id, []),
            feedback_rating=fb_by_msg.get(m.id),
            created_at=m.created_at,
        )
        for m in messages
    ]
