from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.rag.retriever import PgVectorRetriever
from app.rag.state import RAGState


async def retrieve_node(
    state: RAGState,
    session: AsyncSession,
    retriever: PgVectorRetriever,
) -> RAGState:
    query = state.get("rewritten_question") or state["question"]
    doc_id_str = state.get("document_id")
    doc_uuid = UUID(doc_id_str) if doc_id_str else None
    chunks, latency_ms = await retriever.retrieve(
        session=session,
        tenant_id=UUID(state["tenant_id"]),
        query=query,
        document_id=doc_uuid,
        top_k=state.get("top_k"),
        min_score=state.get("min_score"),
    )
    return {
        "retrieved_chunks": chunks,
        "retrieval_latency_ms": latency_ms,
    }
