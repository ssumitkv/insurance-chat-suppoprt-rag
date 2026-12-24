import re

from app.core.config import get_settings
from app.ingestion.chunker import estimate_token_count
from app.rag.state import RetrievedChunk, VerifiedSource

CITATION_RE = re.compile(r"\[(S\d+)\]")


def build_context(
    chunks: list[RetrievedChunk],
    *,
    final_k: int | None = None,
    max_tokens: int | None = None,
) -> tuple[str, list[VerifiedSource]]:
    settings = get_settings()
    limit_k = final_k or settings.retrieval_final_k
    token_budget = max_tokens or settings.max_context_tokens

    seen_texts: set[str] = set()
    sections: list[str] = []
    sources: list[VerifiedSource] = []
    used_tokens = 0

    for chunk in chunks:
        if len(sources) >= limit_k:
            break
        normalized = " ".join(chunk.content.lower().split())
        if normalized in seen_texts:
            continue

        chunk_tokens = estimate_token_count(chunk.content)
        if used_tokens + chunk_tokens > token_budget and sources:
            break

        seen_texts.add(normalized)
        source_id = f"S{len(sources) + 1}"
        heading = f" | Section: {chunk.section_title}" if chunk.section_title else ""
        sections.append(
            f"[{source_id}] Document: {chunk.document_name} (v{chunk.policy_version}) "
            f"| Page {chunk.page_number}{heading}\n"
            f"{chunk.content}"
        )
        sources.append(
            VerifiedSource(
                source_id=source_id,
                document_id=chunk.document_id,
                document_name=chunk.document_name,
                chunk_id=chunk.chunk_id,
                page_number=chunk.page_number,
                section_title=chunk.section_title,
                relevance_score=chunk.relevance_score,
            )
        )
        used_tokens += chunk_tokens

    return "\n\n---\n\n".join(sections), sources


def verify_citations(answer: str, available_sources: list[VerifiedSource]) -> list[VerifiedSource]:
    """Return only authorized sources actually cited in the answer (or all if none cited explicitly)."""
    source_map = {s.source_id: s for s in available_sources}
    cited_ids = []
    for match in CITATION_RE.findall(answer):
        if match in source_map and match not in cited_ids:
            cited_ids.append(match)

    if cited_ids:
        return [source_map[cid] for cid in cited_ids]
    # If the model answered from context without inline bracket tags, return verified sources used.
    return list(available_sources)
