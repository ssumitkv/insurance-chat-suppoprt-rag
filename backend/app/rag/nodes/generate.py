import time
from collections.abc import AsyncIterator

from app.providers.llm import LLMProvider
from app.rag.context_builder import verify_citations
from app.rag.prompts import GROUNDED_CHAT_PROMPT, INSUFFICIENT_CONTEXT_RESPONSE
from app.rag.state import RAGState


async def generate_node(state: RAGState, llm_provider: LLMProvider) -> RAGState:
    if not state.get("sufficient_context"):
        return {
            "answer": INSUFFICIENT_CONTEXT_RESPONSE,
            "sources": [],
            "generation_latency_ms": 0,
        }

    start = time.monotonic()
    model = llm_provider.get_chat_model(streaming=False)
    chain = GROUNDED_CHAT_PROMPT | model
    result = await chain.ainvoke(
        {
            "context": state["context"],
            "chat_history": state.get("chat_history", []),
            "question": state["question"],
        }
    )
    answer = str(result.content).strip()
    latency_ms = int((time.monotonic() - start) * 1000)
    verified = verify_citations(answer, state.get("sources", []))
    return {
        "answer": answer,
        "sources": verified,
        "generation_latency_ms": latency_ms,
    }


async def stream_grounded_answer(
    state: RAGState, llm_provider: LLMProvider
) -> AsyncIterator[str]:
    model = llm_provider.get_chat_model(streaming=True)
    chain = GROUNDED_CHAT_PROMPT | model
    async for chunk in chain.astream(
        {
            "context": state["context"],
            "chat_history": state.get("chat_history", []),
            "question": state["question"],
        }
    ):
        text = chunk.content if isinstance(chunk.content, str) else ""
        if text:
            yield text
