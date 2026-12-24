from uuid import UUID

from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.ingestion.chunker import ChunkCandidate
from app.models.document_chunk import DocumentChunk
from app.providers.embeddings import EmbeddingProvider, validate_embedding_dimension


class EmbeddingIndexer:
    """Generates batched embeddings, validates dimensions, and atomically replaces chunks."""

    def __init__(self, embedding_provider: EmbeddingProvider, batch_size: int | None = None) -> None:
        self.embedding_provider = embedding_provider
        self.batch_size = batch_size or get_settings().embedding_batch_size

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        model = self.embedding_provider.get_embeddings_model()
        all_vectors: list[list[float]] = []
        for i in range(0, len(texts), self.batch_size):
            batch = texts[i : i + self.batch_size]
            vectors = model.embed_documents(batch)
            validate_embedding_dimension(
                vectors,
                expected_dimension=self.embedding_provider.dimension,
                model_name=self.embedding_provider.model_name,
            )
            all_vectors.extend(vectors)
        return all_vectors

    async def replace_document_chunks(
        self,
        session: AsyncSession,
        document_id: UUID,
        chunks: list[ChunkCandidate],
        vectors: list[list[float]],
    ) -> int:
        if len(chunks) != len(vectors):
            raise ValueError("Chunks and embedding vectors count mismatch")

        # Atomic replacement inside caller transaction: deactivate old chunks first,
        # then insert new ones so failures never expose partial chunks.
        await session.execute(
            update(DocumentChunk)
            .where(DocumentChunk.document_id == document_id)
            .values(is_active=False)
        )

        # Upsert/insert fresh active chunks
        for candidate, vector in zip(chunks, vectors, strict=True):
            chunk = DocumentChunk(
                tenant_id=candidate.tenant_id,
                document_id=candidate.document_id,
                chunk_index=candidate.chunk_index,
                page_number=candidate.page_number,
                section_title=candidate.section_title,
                content=candidate.content,
                token_count=candidate.token_count,
                content_hash=candidate.content_hash,
                embedding=vector,
                is_active=True,
            )
            session.add(chunk)

        await session.flush()
        return len(chunks)
