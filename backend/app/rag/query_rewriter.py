import re

from langchain_core.messages import BaseMessage

from app.providers.llm import LLMProvider
from app.rag.prompts import QUERY_REWRITE_PROMPT

FOLLOW_UP_INDICATORS = re.compile(
    r"\b(it|its|that|this|those|these|they|them|their|above|same|what about|how about|and for|also)\b",
    re.IGNORECASE,
)


def needs_rewrite(question: str, chat_history: list[BaseMessage]) -> bool:
    if not chat_history:
        return False
    words = question.strip().split()
    if len(words) <= 6:
        return True
    return bool(FOLLOW_UP_INDICATORS.search(question))


async def rewrite_query(
    question: str,
    chat_history: list[BaseMessage],
    llm_provider: LLMProvider | None,
) -> str:
    if not needs_rewrite(question, chat_history) or llm_provider is None:
        return question

    try:
        model = llm_provider.get_chat_model(streaming=False)
        chain = QUERY_REWRITE_PROMPT | model
        response = await chain.ainvoke(
            {"chat_history": chat_history[-6:], "question": question}
        )
        rewritten = str(response.content).strip().strip('"').strip("'")
        return rewritten if rewritten else question
    except Exception:
        # Fail open to original question rather than blocking retrieval
        return question
