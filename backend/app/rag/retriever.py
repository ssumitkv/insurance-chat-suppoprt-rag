import asyncio
import time
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.providers.embeddings import EmbeddingProvider
from app.rag.state import RetrievedChunk


class PgVectorRetriever:
    """Tenant-isolated semantic retriever enforcing READY, active, and published filters."""

    def __init__(self, embedding_provider: EmbeddingProvider) -> None:
        self.embedding_provider = embedding_provider

    async def retrieve(
        self,
        session: AsyncSession,
        *,
        tenant_id: UUID,
        query: str,
        document_id: UUID | None = None,
        top_k: int | None = None,
        min_score: float | None = None,
    ) -> tuple[list[RetrievedChunk], int]:
        settings = get_settings()
        k = top_k or settings.retrieval_top_k
        threshold = min_score if min_score is not None else settings.retrieval_min_score

        start = time.monotonic()
        emb_model = self.embedding_provider.get_embeddings_model()
        query_vector = await asyncio.to_thread(emb_model.embed_query, query)
        self.embedding_provider.validate_vectors([query_vector])

        distance_expr = DocumentChunk.embedding.cosine_distance(query_vector)
        score_expr = (1 - distance_expr).label("relevance_score")

        stmt = (
            select(
                DocumentChunk.id.label("chunk_id"),
                DocumentChunk.document_id,
                Document.name.label("document_name"),
                Document.version.label("policy_version"),
                Document.category,
                DocumentChunk.page_number,
                DocumentChunk.section_title,
                DocumentChunk.content,
                score_expr,
            )
            .join(Document, DocumentChunk.document_id == Document.id)
            .where(
                DocumentChunk.tenant_id == tenant_id,
                Document.tenant_id == tenant_id,
                DocumentChunk.is_active.is_(True),
                Document.is_active.is_(True),
                Document.is_published.is_(True),
                Document.status == "READY",
                DocumentChunk.embedding.is_not(None),
            )
        )
        if document_id is not None:
            stmt = stmt.where(Document.id == document_id)

        stmt = stmt.order_by(distance_expr.asc()).limit(k)
        rows = (await session.execute(stmt)).all()
        elapsed_ms = int((time.monotonic() - start) * 1000)

        results: list[RetrievedChunk] = []
        for row in rows:
            score = float(row.relevance_score) if row.relevance_score is not None else 0.0
            if score < threshold:
                continue
            results.append(
                RetrievedChunk(
                    chunk_id=row.chunk_id,
                    document_id=row.document_id,
                    document_name=row.document_name,
                    policy_version=row.policy_version,
                    category=row.category,
                    page_number=row.page_number,
                    section_title=row.section_title,
                    content=row.content,
                    relevance_score=round(score, 4),
                )
            )
        return results, elapsed_ms
