import asyncio
import json
import logging
import time
from collections.abc import AsyncIterator
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Request, Response, status
from fastapi.responses import StreamingResponse
from sqlalchemy import select

from app.api.dependencies import CurrentUser, DBSession, provide_embeddings, provide_llm
from app.db.base import utc_now
from app.db.session import AsyncSessionLocal
from app.models.conversation import Conversation
from app.models.message import Message, MessageSource
from app.providers.embeddings import EmbeddingProvider
from app.providers.llm import LLMProvider
from app.rag.context_builder import verify_citations
from app.rag.nodes.generate import stream_grounded_answer
from app.rag.nodes.retrieve import retrieve_node
from app.rag.nodes.rewrite import rewrite_node
from app.rag.nodes.validate import validate_node
from app.rag.prompts import INSUFFICIENT_CONTEXT_RESPONSE
from app.rag.retriever import PgVectorRetriever
from app.rag.state import RAGState
from app.schemas import (
    ConversationCreateRequest,
    ConversationResponse,
    MessageResponse,
    SendMessageRequest,
)
from app.services.conversation_service import (
    derive_title,
    get_conversation_for_user,
    list_messages_with_sources,
    load_chat_history,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/conversations", tags=["conversations"])


def _sse_event(event: str, data: dict[str, object]) -> str:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


@router.post("", response_model=ConversationResponse, status_code=status.HTTP_201_CREATED)
async def create_conversation(
    payload: ConversationCreateRequest, user: CurrentUser, session: DBSession
) -> ConversationResponse:
    conv = Conversation(
        tenant_id=user.tenant_id,
        user_id=user.id,
        title=(payload.title or "New conversation").strip()[:255],
        selected_document_id=payload.selected_document_id,
    )
    session.add(conv)
    await session.commit()
    await session.refresh(conv)
    return ConversationResponse.model_validate(conv)


@router.get("", response_model=list[ConversationResponse])
async def list_conversations(user: CurrentUser, session: DBSession) -> list[ConversationResponse]:
    rows = (
        await session.execute(
            select(Conversation)
            .where(Conversation.tenant_id == user.tenant_id, Conversation.user_id == user.id)
            .order_by(Conversation.updated_at.desc())
        )
    ).scalars().all()
    return [ConversationResponse.model_validate(c) for c in rows]


@router.get("/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(
    conversation_id: UUID, user: CurrentUser, session: DBSession
) -> ConversationResponse:
    conv = await get_conversation_for_user(
        session, conversation_id=conversation_id, tenant_id=user.tenant_id, user_id=user.id
    )
    return ConversationResponse.model_validate(conv)


@router.delete("/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_conversation(
    conversation_id: UUID, user: CurrentUser, session: DBSession
) -> Response:
    conv = await get_conversation_for_user(
        session, conversation_id=conversation_id, tenant_id=user.tenant_id, user_id=user.id
    )
    await session.delete(conv)
    await session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{conversation_id}/messages", response_model=list[MessageResponse])
async def get_messages(
    conversation_id: UUID, user: CurrentUser, session: DBSession
) -> list[MessageResponse]:
    await get_conversation_for_user(
        session, conversation_id=conversation_id, tenant_id=user.tenant_id, user_id=user.id
    )
    return await list_messages_with_sources(session, conversation_id, user.id)


@router.post("/{conversation_id}/messages")
async def stream_message(
    conversation_id: UUID,
    payload: SendMessageRequest,
    request: Request,
    user: CurrentUser,
    session: DBSession,
    llm_provider: Annotated[LLMProvider, Depends(provide_llm)],
    embedding_provider: Annotated[EmbeddingProvider, Depends(provide_embeddings)],
) -> StreamingResponse:
    conv = await get_conversation_for_user(
        session, conversation_id=conversation_id, tenant_id=user.tenant_id, user_id=user.id
    )

    chat_history = await load_chat_history(session, conversation_id)
    target_doc_id = payload.document_id or conv.selected_document_id

    # Persist user message before starting stream
    user_msg = Message(
        conversation_id=conversation_id,
        role="USER",
        content=payload.message.strip(),
        status="COMPLETED",
    )
    session.add(user_msg)
    if conv.title == "New conversation":
        conv.title = derive_title(payload.message)
    conv.updated_at = utc_now()
    await session.commit()

    # Placeholder assistant message for reliable persistence on completion/interruption
    assistant_msg = Message(
        conversation_id=conversation_id,
        role="ASSISTANT",
        content="",
        status="STREAMING",
        model_name=llm_provider.model_name,
    )
    session.add(assistant_msg)
    await session.commit()
    assistant_msg_id = assistant_msg.id

    async def event_stream() -> AsyncIterator[str]:
        accumulated: list[str] = []
        retrieval_latency_ms = 0
        generation_latency_ms = 0
        verified_sources = []
        final_status = "COMPLETED"

        try:
            state: RAGState = {
                "tenant_id": str(user.tenant_id),
                "user_id": str(user.id),
                "conversation_id": str(conversation_id),
                "document_id": str(target_doc_id) if target_doc_id else None,
                "question": payload.message.strip(),
                "chat_history": chat_history,
            }

            async with AsyncSessionLocal() as rag_session:
                yield _sse_event("status", {"stage": "REWRITING_QUERY"})
                state.update(await rewrite_node(state, llm_provider))

                yield _sse_event("status", {"stage": "RETRIEVING"})
                retriever = PgVectorRetriever(embedding_provider)
                state.update(await retrieve_node(state, rag_session, retriever))
                retrieval_latency_ms = state.get("retrieval_latency_ms", 0)

                state.update(await validate_node(state))

            if not state.get("sufficient_context"):
                answer = INSUFFICIENT_CONTEXT_RESPONSE
                accumulated.append(answer)
                yield _sse_event("token", {"text": answer})
                yield _sse_event("sources", {"sources": []})
            else:
                yield _sse_event("status", {"stage": "GENERATING"})
                gen_start = time.monotonic()
                async for token in stream_grounded_answer(state, llm_provider):
                    if await request.is_disconnected():
                        final_status = "INTERRUPTED"
                        break
                    accumulated.append(token)
                    yield _sse_event("token", {"text": token})
                generation_latency_ms = int((time.monotonic() - gen_start) * 1000)

                full_text = "".join(accumulated)
                verified_sources = verify_citations(full_text, state.get("sources", []))
                yield _sse_event(
                    "sources", {"sources": [s.to_dict() for s in verified_sources]}
                )

            yield _sse_event("done", {"message_id": str(assistant_msg_id)})
        except asyncio.CancelledError:
            final_status = "INTERRUPTED"
            raise
        except Exception as exc:
            final_status = "FAILED"
            logger.exception("Streaming RAG failure", extra={"extra": {"error": str(exc)}})
            yield _sse_event(
                "error",
                {
                    "code": "MODEL_UNAVAILABLE",
                    "message": "Unable to generate response. Verify Ollama is running and models are pulled.",
                },
            )
        finally:
            async with AsyncSessionLocal() as save_session:
                msg = await save_session.get(Message, assistant_msg_id)
                if msg is not None:
                    msg.content = "".join(accumulated)
                    msg.status = final_status
                    msg.retrieval_latency_ms = retrieval_latency_ms
                    msg.generation_latency_ms = generation_latency_ms
                    for src in verified_sources:
                        save_session.add(
                            MessageSource(
                                message_id=msg.id,
                                document_id=src.document_id,
                                chunk_id=src.chunk_id,
                                source_id=src.source_id,
                                page_number=src.page_number,
                                section_title=src.section_title,
                                relevance_score=src.relevance_score,
                            )
                        )
                    await save_session.commit()

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache, no-transform",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
