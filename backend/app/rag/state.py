from dataclasses import dataclass
from typing import TypedDict
from uuid import UUID

from langchain_core.messages import BaseMessage


@dataclass(frozen=True)
class RetrievedChunk:
    chunk_id: UUID
    document_id: UUID
    document_name: str
    policy_version: str
    category: str
    page_number: int
    section_title: str | None
    content: str
    relevance_score: float


@dataclass(frozen=True)
class VerifiedSource:
    source_id: str
    document_id: UUID
    document_name: str
    chunk_id: UUID
    page_number: int
    section_title: str | None
    relevance_score: float | None

    def to_dict(self) -> dict[str, object]:
        return {
            "source_id": self.source_id,
            "document_id": str(self.document_id),
            "document_name": self.document_name,
            "chunk_id": str(self.chunk_id),
            "page_number": self.page_number,
            "section_title": self.section_title,
            "relevance_score": self.relevance_score,
        }


class RAGState(TypedDict, total=False):
    tenant_id: str
    user_id: str
    conversation_id: str
    document_id: str | None
    question: str
    rewritten_question: str | None
    chat_history: list[BaseMessage]
    retrieved_chunks: list[RetrievedChunk]
    context: str
    sources: list[VerifiedSource]
    answer: str
    sufficient_context: bool
    retrieval_latency_ms: int
    generation_latency_ms: int
    top_k: int | None
    final_k: int | None
    min_score: float | None
