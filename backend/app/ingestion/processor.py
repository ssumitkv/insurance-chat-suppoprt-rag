import asyncio
import logging
import time
from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.ingestion.chunker import ChunkingService
from app.ingestion.embedding_indexer import EmbeddingIndexer
from app.ingestion.pdf_loader import extract_pdf_pages
from app.models.document import Document
from app.models.ingestion_job import IngestionJob
from app.providers.embeddings import EmbeddingProvider
from app.providers.storage import StorageProvider

logger = logging.getLogger(__name__)


async def _set_stage(
    session: AsyncSession, document: Document, job: IngestionJob, stage: str
) -> None:
    document.status = stage
    job.stage = stage
    await session.commit()


class IngestionProcessor:
    """Executes the full PDF ingestion lifecycle: EXTRACTING -> CHUNKING -> EMBEDDING -> INDEXING -> READY."""

    def __init__(
        self,
        storage_provider: StorageProvider,
        embedding_provider: EmbeddingProvider,
        chunker: ChunkingService | None = None,
    ) -> None:
        self.storage = storage_provider
        self.embedding_provider = embedding_provider
        self.chunker = chunker or ChunkingService()
        self.indexer = EmbeddingIndexer(embedding_provider)

    async def process_job(self, session: AsyncSession, job: IngestionJob, document: Document) -> None:
        start_time = time.monotonic()
        try:
            # 1. Extract PDF text
            await _set_stage(session, document, job, "EXTRACTING")
            pdf_bytes = await asyncio.to_thread(self.storage.read, document.storage_key)
            pages = await asyncio.to_thread(extract_pdf_pages, pdf_bytes)
            document.page_count = len(pages)
            document.extracted_text = "\n\n".join(
                f"--- Page {p.page_number} ---\n{p.text}" for p in pages
            )

            # 2. Chunk text preserving page & section metadata
            await _set_stage(session, document, job, "CHUNKING")
            chunks = self.chunker.chunk_pages(
                pages,
                tenant_id=document.tenant_id,
                document_id=document.id,
                document_name=document.name,
                policy_version=document.version,
                category=document.category,
            )
            if not chunks:
                raise ValueError("No indexable chunks were produced from the PDF.")

            # 3. Generate embeddings in batches & validate dimensions
            await _set_stage(session, document, job, "EMBEDDING")
            vectors = await asyncio.to_thread(
                self.indexer.embed_texts, [c.content for c in chunks]
            )

            # 4. Atomic vector indexing in pgvector
            await _set_stage(session, document, job, "INDEXING")
            await self.indexer.replace_document_chunks(
                session=session,
                document_id=document.id,
                chunks=chunks,
                vectors=vectors,
            )

            # 5. Complete — keep is_published separate for admin review
            document.status = "READY"
            job.stage = "READY"
            job.status = "COMPLETED"
            job.error_message = None
            job.completed_at = datetime.now(UTC)
            await session.commit()

            elapsed_ms = int((time.monotonic() - start_time) * 1000)
            logger.info(
                "Document ingestion completed",
                extra={
                    "extra": {
                        "document_id": str(document.id),
                        "job_id": str(job.id),
                        "chunks": len(chunks),
                        "pages": len(pages),
                        "duration_ms": elapsed_ms,
                    }
                },
            )
        except Exception as exc:
            await session.rollback()
            logger.exception(
                "Document ingestion failed",
                extra={
                    "extra": {
                        "document_id": str(document.id),
                        "job_id": str(job.id),
                        "error": str(exc),
                    }
                },
            )
            # Re-fetch cleanly to record failure status
            doc = await session.get(Document, document.id)
            j = await session.get(IngestionJob, job.id)
            if doc is not None:
                doc.status = "FAILED"
            if j is not None:
                j.status = "FAILED"
                j.error_message = str(exc)[:2000]
                j.completed_at = datetime.now(UTC)
            await session.commit()
            raise
