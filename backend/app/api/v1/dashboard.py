from fastapi import APIRouter
from sqlalchemy import func, select

from app.api.dependencies import AdminUser, DBSession
from app.models.conversation import Conversation
from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.models.feedback import MessageFeedback
from app.models.message import Message
from app.schemas import (
    AnalyticsOverviewResponse,
    ConversationResponse,
    DashboardStatsResponse,
    DocumentResponse,
)

router = APIRouter(prefix="/admin", tags=["admin-dashboard"])

PROCESSING_STATUSES = ("UPLOADED", "EXTRACTING", "CHUNKING", "EMBEDDING", "INDEXING")


@router.get("/dashboard/stats", response_model=DashboardStatsResponse)
async def get_dashboard_stats(admin: AdminUser, session: DBSession) -> DashboardStatsResponse:
    tid = admin.tenant_id
    total_docs = (
        await session.execute(select(func.count(Document.id)).where(Document.tenant_id == tid))
    ).scalar_one()
    ready_docs = (
        await session.execute(
            select(func.count(Document.id)).where(
                Document.tenant_id == tid, Document.status == "READY"
            )
        )
    ).scalar_one()
    processing_docs = (
        await session.execute(
            select(func.count(Document.id)).where(
                Document.tenant_id == tid, Document.status.in_(PROCESSING_STATUSES)
            )
        )
    ).scalar_one()
    failed_docs = (
        await session.execute(
            select(func.count(Document.id)).where(
                Document.tenant_id == tid, Document.status == "FAILED"
            )
        )
    ).scalar_one()
    published_docs = (
        await session.execute(
            select(func.count(Document.id)).where(
                Document.tenant_id == tid,
                Document.is_published.is_(True),
                Document.is_active.is_(True),
            )
        )
    ).scalar_one()
    total_chunks = (
        await session.execute(
            select(func.count(DocumentChunk.id)).where(
                DocumentChunk.tenant_id == tid, DocumentChunk.is_active.is_(True)
            )
        )
    ).scalar_one()
    total_conversations = (
        await session.execute(
            select(func.count(Conversation.id)).where(Conversation.tenant_id == tid)
        )
    ).scalar_one()

    recent_docs = (
        await session.execute(
            select(Document)
            .where(Document.tenant_id == tid)
            .order_by(Document.created_at.desc())
            .limit(5)
        )
    ).scalars().all()
    recent_convs = (
        await session.execute(
            select(Conversation)
            .where(Conversation.tenant_id == tid)
            .order_by(Conversation.updated_at.desc())
            .limit(5)
        )
    ).scalars().all()

    return DashboardStatsResponse(
        total_documents=int(total_docs),
        ready_documents=int(ready_docs),
        processing_documents=int(processing_docs),
        failed_documents=int(failed_docs),
        published_documents=int(published_docs),
        total_chunks=int(total_chunks),
        total_conversations=int(total_conversations),
        recent_documents=[DocumentResponse.model_validate(d) for d in recent_docs],
        recent_conversations=[ConversationResponse.model_validate(c) for c in recent_convs],
    )


@router.get("/analytics/overview", response_model=AnalyticsOverviewResponse)
async def get_analytics_overview(
    admin: AdminUser, session: DBSession
) -> AnalyticsOverviewResponse:
    tid = admin.tenant_id
    total_messages = (
        await session.execute(
            select(func.count(Message.id))
            .join(Conversation, Message.conversation_id == Conversation.id)
            .where(Conversation.tenant_id == tid)
        )
    ).scalar_one()
    fb_up = (
        await session.execute(
            select(func.count(MessageFeedback.id))
            .join(Message, MessageFeedback.message_id == Message.id)
            .join(Conversation, Message.conversation_id == Conversation.id)
            .where(Conversation.tenant_id == tid, MessageFeedback.rating == "UP")
        )
    ).scalar_one()
    fb_down = (
        await session.execute(
            select(func.count(MessageFeedback.id))
            .join(Message, MessageFeedback.message_id == Message.id)
            .join(Conversation, Message.conversation_id == Conversation.id)
            .where(Conversation.tenant_id == tid, MessageFeedback.rating == "DOWN")
        )
    ).scalar_one()
    avg_ret = (
        await session.execute(
            select(func.avg(Message.retrieval_latency_ms))
            .join(Conversation, Message.conversation_id == Conversation.id)
            .where(Conversation.tenant_id == tid, Message.retrieval_latency_ms.is_not(None))
        )
    ).scalar_one()
    avg_gen = (
        await session.execute(
            select(func.avg(Message.generation_latency_ms))
            .join(Conversation, Message.conversation_id == Conversation.id)
            .where(Conversation.tenant_id == tid, Message.generation_latency_ms.is_not(None))
        )
    ).scalar_one()

    status_rows = (
        await session.execute(
            select(Document.status, func.count(Document.id))
            .where(Document.tenant_id == tid)
            .group_by(Document.status)
        )
    ).all()
    category_rows = (
        await session.execute(
            select(Document.category, func.count(Document.id))
            .where(Document.tenant_id == tid)
            .group_by(Document.category)
        )
    ).all()

    return AnalyticsOverviewResponse(
        total_messages=int(total_messages),
        total_feedback_up=int(fb_up),
        total_feedback_down=int(fb_down),
        avg_retrieval_latency_ms=round(float(avg_ret), 1) if avg_ret is not None else None,
        avg_generation_latency_ms=round(float(avg_gen), 1) if avg_gen is not None else None,
        status_breakdown={str(s): int(c) for s, c in status_rows},
        category_breakdown={str(k): int(c) for k, c in category_rows},
    )
