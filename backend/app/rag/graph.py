from functools import partial

from langgraph.graph import END, START, StateGraph
from sqlalchemy.ext.asyncio import AsyncSession

from app.providers.embeddings import EmbeddingProvider
from app.providers.llm import LLMProvider
from app.rag.nodes.generate import generate_node
from app.rag.nodes.retrieve import retrieve_node
from app.rag.nodes.rewrite import rewrite_node
from app.rag.nodes.validate import validate_node
from app.rag.retriever import PgVectorRetriever
from app.rag.state import RAGState


def _route_after_validate(state: RAGState) -> str:
    return "generate" if state.get("sufficient_context") else END


def build_rag_graph(
    *,
    session: AsyncSession,
    llm_provider: LLMProvider,
    embedding_provider: EmbeddingProvider,
    include_generate: bool = True,
):
    """Build deterministic LangGraph StateGraph for InsureAI RAG."""
    retriever = PgVectorRetriever(embedding_provider)
    workflow = StateGraph(RAGState)

    workflow.add_node("rewrite", partial(rewrite_node, llm_provider=llm_provider))
    workflow.add_node("retrieve", partial(retrieve_node, session=session, retriever=retriever))
    workflow.add_node("validate", validate_node)

    workflow.add_edge(START, "rewrite")
    workflow.add_edge("rewrite", "retrieve")
    workflow.add_edge("retrieve", "validate")

    if include_generate:
        workflow.add_node("generate", partial(generate_node, llm_provider=llm_provider))
        workflow.add_conditional_edges(
            "validate", _route_after_validate, {"generate": "generate", END: END}
        )
        workflow.add_edge("generate", END)
    else:
        workflow.add_edge("validate", END)

    return workflow.compile()
