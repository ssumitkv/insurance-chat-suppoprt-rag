from uuid import uuid4

import pytest

from app.core.exceptions import ValidationAppError
from app.ingestion.chunker import ChunkingService
from app.ingestion.pdf_loader import ExtractedPage
from app.providers.embeddings import EmbeddingDimensionError, validate_embedding_dimension
from app.providers.storage import LocalStorageProvider
from app.rag.context_builder import build_context, verify_citations
from app.rag.nodes.validate import validate_node
from app.rag.prompts import INSUFFICIENT_CONTEXT_RESPONSE
from app.rag.query_rewriter import needs_rewrite
from app.rag.state import RetrievedChunk
from app.services.document_service import validate_pdf_upload
from langchain_core.messages import HumanMessage


def test_validate_pdf_upload_accepts_valid_pdf():
    checksum = validate_pdf_upload("policy.pdf", "application/pdf", b"%PDF-1.7 sample bytes")
    assert len(checksum) == 64


def test_validate_pdf_upload_rejects_non_pdf_extension():
    with pytest.raises(ValidationAppError) as exc:
        validate_pdf_upload("policy.txt", "text/plain", b"hello")
    assert exc.value.code == "INVALID_FILE_TYPE"


def test_validate_pdf_upload_rejects_empty_file():
    with pytest.raises(ValidationAppError) as exc:
        validate_pdf_upload("empty.pdf", "application/pdf", b"")
    assert exc.value.code == "EMPTY_FILE"


def test_validate_pdf_upload_rejects_bad_signature():
    with pytest.raises(ValidationAppError) as exc:
        validate_pdf_upload("fake.pdf", "application/pdf", b"not a real pdf")
    assert exc.value.code == "INVALID_PDF"


def test_chunking_preserves_page_and_section_metadata():
    service = ChunkingService(chunk_size=100, chunk_overlap=20)
    pages = [
        ExtractedPage(
            page_number=4,
            text="Maternity expenses are covered after 24 months of continuous coverage. " * 20,
            section_title="SECTION 4 — MATERNITY BENEFITS",
            char_count=1400,
        )
    ]
    chunks = service.chunk_pages(
        pages,
        tenant_id=uuid4(),
        document_id=uuid4(),
        document_name="Health Secure Gold",
        policy_version="2026.1",
        category="HEALTH",
    )
    assert len(chunks) >= 2
    assert all(c.page_number == 4 for c in chunks)
    assert all(c.section_title == "SECTION 4 — MATERNITY BENEFITS" for c in chunks)
    assert chunks[0].chunk_index == 0
    assert chunks[1].chunk_index == 1


def test_embedding_dimension_validation():
    validate_embedding_dimension([[0.1] * 768], expected_dimension=768, model_name="nomic-embed-text")
    with pytest.raises(EmbeddingDimensionError):
        validate_embedding_dimension([[0.1] * 512], expected_dimension=768, model_name="nomic-embed-text")


def test_storage_prevents_path_traversal(tmp_path):
    store = LocalStorageProvider(tmp_path)
    with pytest.raises(ValidationAppError):
        store.resolve_path("../../etc/passwd")
    key = store.generate_key(uuid4())
    assert store.save(key, b"%PDF-1.4 test") == 12
    assert store.exists(key)
    assert store.read(key) == b"%PDF-1.4 test"
    store.delete(key)
    assert not store.exists(key)


def test_context_builder_and_citation_verification():
    doc_id = uuid4()
    chunks = [
        RetrievedChunk(
            chunk_id=uuid4(),
            document_id=doc_id,
            document_name="Health Secure Gold",
            policy_version="2026.1",
            category="HEALTH",
            page_number=4,
            section_title="Maternity Benefits",
            content="The maternity waiting period is 24 months.",
            relevance_score=0.91,
        ),
        RetrievedChunk(
            chunk_id=uuid4(),
            document_id=doc_id,
            document_name="Health Secure Gold",
            policy_version="2026.1",
            category="HEALTH",
            page_number=8,
            section_title="Exclusions",
            content="Cosmetic surgery is excluded unless reconstructive.",
            relevance_score=0.82,
        ),
    ]
    context, sources = build_context(chunks, final_k=5)
    assert "[S1]" in context and "[S2]" in context
    assert len(sources) == 2

    # Model cites S1 and hallucinates S99 -> only S1 is emitted
    verified = verify_citations("Waiting period is 24 months [S1] [S99].", sources)
    assert [s.source_id for s in verified] == ["S1"]


@pytest.mark.asyncio
async def test_validate_node_short_circuits_insufficient_context():
    result = await validate_node({"retrieved_chunks": []})
    assert result["sufficient_context"] is False
    assert result["answer"] == INSUFFICIENT_CONTEXT_RESPONSE
    assert result["sources"] == []


def test_query_rewriter_detection():
    assert needs_rewrite("What is the maternity waiting period?", []) is False
    assert needs_rewrite("What about the maximum amount?", [HumanMessage(content="maternity?")]) is True
    assert needs_rewrite("What is it?", [HumanMessage(content="PED?")]) is True
