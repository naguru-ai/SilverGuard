from uuid import uuid4

from langgraph.types import Command

from agent.full_graph import silverguard_graph


def run_test():

    user_id = f"silverguard-e2e-{uuid4()}"

    config = {
        "configurable": {
            "thread_id": f"case-{uuid4()}"
        }
    }

    # ---------------------------------
    # TURN 1 — incomplete profile
    # ---------------------------------

    first = silverguard_graph.invoke(
        {
            "user_id": user_id,
            "memory_context": [],
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "My mother is 79, lives in Texas, gets about "
                        "$2,400 a month, and we're looking at nursing home care."
                    ),
                }
            ],
            "state": None,
            "age": None,
            "monthly_income": None,
            "countable_resources": None,
            "care_type": None,
            "disability_status": None,
            "texas_resident": None,
            "missing_fields": [],
            "profile_errors": [],
            "profile_confirmed": False,
            "next_action": None,
            "assistant_response": None,
            "retrieved_policy": [],
            "policy_supported": False,
            "active_rules": [],
            "requirements_result": None,
            "needs_human_review": False,
            "assessment_status": None,
            "assessment_summary": None,
            "next_steps": [],
        },
        config=config,
    )

    print("\nTURN 1")
    print(first["assistant_response"])

    assert first["missing_fields"] == [
        "countable_resources"
    ]

    assert (
        first["next_action"]
        == "ask_missing_information"
    )

    # ---------------------------------
    # TURN 2 — supply missing information
    # ---------------------------------

    second = silverguard_graph.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "She has about $1,500 in countable resources."
                    ),
                }
            ]
        },
        config=config,
    )

    print("\nTURN 2")
    print("Age:", second["age"])
    print("Income:", second["monthly_income"])
    print("Resources:", second["countable_resources"])

    assert second["age"] == 79
    assert second["monthly_income"] == 2400
    assert second["countable_resources"] == 1500
    assert second["missing_fields"] == []

    assert "__interrupt__" in second

    print("\nPROFILE CONFIRMATION")
    print(second["__interrupt__"])

    # ---------------------------------
    # HUMAN CONFIRMS
    # ---------------------------------

    final = silverguard_graph.invoke(
        Command(resume="confirm"),
        config=config,
    )

    print("\nFINAL ASSESSMENT STATUS")
    print(final["assessment_status"])

    print("\nREQUIREMENT RESULTS")

    for result in final["requirements_result"]:
        print(
            result["rule_id"],
            "->",
            result["status"],
        )

    print("\nFINAL EXPLANATION")
    print(final["assessment_summary"])

    # ---------------------------------
    # Assertions
    # ---------------------------------

    assert final["profile_confirmed"] is True

    assert final["policy_supported"] is True

    assert final["active_rules"]

    assert final["requirements_result"]

    assert (
        final["assessment_status"]
        == "human_review_required"
    )

    assert final["needs_human_review"] is True

    assert final["assessment_summary"]

    print("\nEND-TO-END SILVERGUARD AGENT TEST PASSED.")


if __name__ == "__main__":
    run_test()
