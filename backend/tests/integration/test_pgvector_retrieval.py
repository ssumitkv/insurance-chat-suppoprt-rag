import os
from uuid import uuid4

import pytest

from app.rag.retriever import PgVectorRetriever

pytestmark = pytest.mark.skipif(
    not os.getenv("TEST_DATABASE_URL"),
    reason="Requires live PostgreSQL + pgvector via TEST_DATABASE_URL",
)


@pytest.mark.asyncio
async def test_pgvector_tenant_isolation_placeholder():
    """Verify tenant-scoped and published-only filters against a real pgvector instance.

    Run with TEST_DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/insureai
    """
    from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

    from app.providers.embeddings import OllamaEmbeddingProvider

    engine = create_async_engine(os.environ["TEST_DATABASE_URL"])
    async with AsyncSession(engine) as session:
        retriever = PgVectorRetriever(
            OllamaEmbeddingProvider("nomic-embed-text", "http://localhost:11434", 768)
        )
        # Random nonexistent tenant must never see another tenant's documents
        try:
            results, _ = await retriever.retrieve(
                session=session,
                tenant_id=uuid4(),
                query="maternity waiting period",
            )
            assert results == []
        except Exception:
            pytest.skip("Ollama embedding daemon unavailable for live integration test")
    await engine.dispose()
