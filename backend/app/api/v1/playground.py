from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.dependencies import AdminUser, DBSession, provide_embeddings, provide_llm
from app.providers.embeddings import EmbeddingProvider
from app.providers.llm import LLMProvider
from app.rag.graph import build_rag_graph
from app.rag.state import RAGState
from app.schemas import (
    MessageSourceResponse,
    PlaygroundChatResponse,
    PlaygroundChunkResult,
    PlaygroundRequest,
    PlaygroundRetrieveResponse,
)

router = APIRouter(prefix="/admin/playground", tags=["admin-playground"])


def _format_retrieve(question: str, result: RAGState) -> PlaygroundRetrieveResponse:
    chunks = [
        PlaygroundChunkResult(
            chunk_id=c.chunk_id,
            document_id=c.document_id,
            document_name=c.document_name,
            policy_version=c.policy_version,
            page_number=c.page_number,
            section_title=c.section_title,
            content=c.content,
            relevance_score=c.relevance_score,
        )
        for c in result.get("retrieved_chunks", [])
    ]
    sources = [
        MessageSourceResponse(
            source_id=s.source_id,
            document_id=s.document_id,
            document_name=s.document_name,
            chunk_id=s.chunk_id,
            page_number=s.page_number,
            section_title=s.section_title,
            relevance_score=s.relevance_score,
        )
        for s in result.get("sources", [])
    ]
    return PlaygroundRetrieveResponse(
        question=question,
        rewritten_question=result.get("rewritten_question") or question,
        chunks=chunks,
        context=result.get("context", ""),
        sources=sources,
        sufficient_context=bool(result.get("sufficient_context", False)),
        retrieval_latency_ms=int(result.get("retrieval_latency_ms", 0)),
    )


@router.post("/retrieve", response_model=PlaygroundRetrieveResponse)
async def playground_retrieve(
    payload: PlaygroundRequest,
    admin: AdminUser,
    session: DBSession,
    llm_provider: Annotated[LLMProvider, Depends(provide_llm)],
    embedding_provider: Annotated[EmbeddingProvider, Depends(provide_embeddings)],
) -> PlaygroundRetrieveResponse:
    graph = build_rag_graph(
        session=session,
        llm_provider=llm_provider,
        embedding_provider=embedding_provider,
        include_generate=False,
    )
    result = await graph.ainvoke(
        {
            "tenant_id": str(admin.tenant_id),
            "user_id": str(admin.id),
            "conversation_id": "playground",
            "document_id": str(payload.document_id) if payload.document_id else None,
            "question": payload.question,
            "chat_history": [],
            "top_k": payload.top_k,
            "final_k": payload.final_k,
            "min_score": payload.min_score,
        }
    )
    return _format_retrieve(payload.question, result)


@router.post("/chat", response_model=PlaygroundChatResponse)
async def playground_chat(
    payload: PlaygroundRequest,
    admin: AdminUser,
    session: DBSession,
    llm_provider: Annotated[LLMProvider, Depends(provide_llm)],
    embedding_provider: Annotated[EmbeddingProvider, Depends(provide_embeddings)],
) -> PlaygroundChatResponse:
    graph = build_rag_graph(
        session=session,
        llm_provider=llm_provider,
        embedding_provider=embedding_provider,
        include_generate=True,
    )
    result = await graph.ainvoke(
        {
            "tenant_id": str(admin.tenant_id),
            "user_id": str(admin.id),
            "conversation_id": "playground",
            "document_id": str(payload.document_id) if payload.document_id else None,
            "question": payload.question,
            "chat_history": [],
            "top_k": payload.top_k,
            "final_k": payload.final_k,
            "min_score": payload.min_score,
        }
    )
    base = _format_retrieve(payload.question, result)
    return PlaygroundChatResponse(
        **base.model_dump(),
        answer=result.get("answer", ""),
        generation_latency_ms=int(result.get("generation_latency_ms", 0)),
    )
