from app.providers.llm import LLMProvider
from app.rag.query_rewriter import rewrite_query
from app.rag.state import RAGState


async def rewrite_node(state: RAGState, llm_provider: LLMProvider | None) -> RAGState:
    rewritten = await rewrite_query(
        question=state["question"],
        chat_history=state.get("chat_history", []),
        llm_provider=llm_provider,
    )
    return {"rewritten_question": rewritten}
