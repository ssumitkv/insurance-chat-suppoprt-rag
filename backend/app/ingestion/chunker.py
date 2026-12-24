import hashlib
from dataclasses import dataclass
from uuid import UUID

from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.config import get_settings
from app.ingestion.pdf_loader import ExtractedPage


@dataclass(frozen=True)
class ChunkCandidate:
    tenant_id: UUID
    document_id: UUID
    document_name: str
    policy_version: str
    category: str
    page_number: int
    section_title: str | None
    chunk_index: int
    content: str
    token_count: int
    content_hash: str


def estimate_token_count(text: str) -> int:
    # Simple deterministic approximation (~4 chars/token) avoiding extra tokenizer downloads
    return max(1, len(text) // 4)


def compute_content_hash(page_number: int, content: str) -> str:
    normalized = f"p{page_number}:{' '.join(content.split())}"
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


class ChunkingService:
    """Section- and page-aware chunker preserving metadata for RAG citations."""

    def __init__(self, chunk_size: int | None = None, chunk_overlap: int | None = None) -> None:
        settings = get_settings()
        self.chunk_size = chunk_size or settings.chunk_size
        self.chunk_overlap = (
            chunk_overlap if chunk_overlap is not None else settings.chunk_overlap
        )
        # Recursive splitter uses characters; approximate tokens -> chars (1 token ~ 4 chars)
        self._splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size * 4,
            chunk_overlap=self.chunk_overlap * 4,
            separators=["\n\n", "\n", ". ", " ", ""],
            length_function=len,
        )

    def chunk_pages(
        self,
        pages: list[ExtractedPage],
        *,
        tenant_id: UUID,
        document_id: UUID,
        document_name: str,
        policy_version: str,
        category: str,
    ) -> list[ChunkCandidate]:
        chunks: list[ChunkCandidate] = []
        seen_hashes: set[str] = set()
        chunk_idx = 0

        for page in pages:
            if not page.text.strip():
                continue
            pieces = self._splitter.split_text(page.text)
            for piece in pieces:
                text = piece.strip()
                if not text:
                    continue
                content_hash = compute_content_hash(page.page_number, text)
                if content_hash in seen_hashes:
                    continue
                seen_hashes.add(content_hash)

                chunks.append(
                    ChunkCandidate(
                        tenant_id=tenant_id,
                        document_id=document_id,
                        document_name=document_name,
                        policy_version=policy_version,
                        category=category,
                        page_number=page.page_number,
                        section_title=page.section_title,
                        chunk_index=chunk_idx,
                        content=text,
                        token_count=estimate_token_count(text),
                        content_hash=content_hash,
                    )
                )
                chunk_idx += 1

        return chunks
