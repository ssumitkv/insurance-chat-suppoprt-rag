from app.rag.context_builder import build_context
from app.rag.prompts import INSUFFICIENT_CONTEXT_RESPONSE
from app.rag.state import RAGState


async def validate_node(state: RAGState) -> RAGState:
    chunks = state.get("retrieved_chunks", [])
    if not chunks:
        return {
            "sufficient_context": False,
            "context": "",
            "sources": [],
            "answer": INSUFFICIENT_CONTEXT_RESPONSE,
        }
    context, sources = build_context(chunks, final_k=state.get("final_k"))
    if not context.strip() or not sources:
        return {
            "sufficient_context": False,
            "context": "",
            "sources": [],
            "answer": INSUFFICIENT_CONTEXT_RESPONSE,
        }
    return {
        "sufficient_context": True,
        "context": context,
        "sources": sources,
    }
