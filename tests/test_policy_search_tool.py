from tools.policy_search import (
    search_policy,
    search_policy_evidence,
)


def run_test():

    question = (
        "What is the Texas Medicaid resource limit "
        "for one person?"
    )

    print("\nRAW WEEK 2 PIPELINE WRAPPER")

    result = search_policy_evidence(question)

    print("Supported:", result["supported"])
    print(
        "Retrieved:",
        len(result["retrieved_matches"])
    )
    print(
        "Reranked:",
        len(result["reranked_matches"])
    )

    assert result["supported"] is True
    assert result["retrieved_matches"]
    assert result["reranked_matches"]

    print("\nLANGCHAIN TOOL CALL")

    tool_result = search_policy.invoke(
        {
            "question": question
        }
    )

    assert tool_result["supported"] is True
    assert tool_result["reranked_matches"]

    print("LangChain search_policy tool works.")
    print("\nWeek 2 RAG reuse test passed.")


if __name__ == "__main__":
    run_test()
