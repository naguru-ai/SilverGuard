from typing import Dict, Any

from langchain_core.tools import tool

from silverguard_graph import (
    retrieve_policy,
    rerank_policy,
    check_support,
)


def search_policy_evidence(question: str) -> Dict[str, Any]:
    """
    Reuse the Week 2 SilverGuard retrieval, reranking,
    and support-checking pipeline.

    Returns policy evidence rather than generating
    a final user-facing answer.
    """

    state = {
        "question": question
    }

    # Week 2 retrieval
    retrieval_result = retrieve_policy(state)
    state.update(retrieval_result)

    # Week 2 LLM reranking
    rerank_result = rerank_policy(state)
    state.update(rerank_result)

    # Week 2 support check
    support_result = check_support(state)
    state.update(support_result)

    return {
        "question": question,
        "supported": state.get("supported", False),
        "retrieved_matches": state.get(
            "retrieved_matches",
            []
        ),
        "reranked_matches": state.get(
            "reranked_matches",
            []
        ),
    }


@tool
def search_policy(question: str) -> Dict[str, Any]:
    """
    Search authoritative Texas HHSC Medicaid long-term-care
    policy for evidence relevant to a question.
    """

    return search_policy_evidence(question)
