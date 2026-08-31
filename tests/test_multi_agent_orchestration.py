from uuid import uuid4

from langgraph.types import Command

from agent.multi_agent_graph import (
    multi_agent_graph,
)


def run_test():

    config = {
        "configurable": {
            "thread_id":
                f"multi-agent-{uuid4()}"
        }
    }

    first = multi_agent_graph.invoke(
        {
            "user_id":
                f"user-{uuid4()}",
            "memory_context": [],
            "agent_path": [],
            "review_notes": [],
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "My mother is 79, lives in "
                        "Texas, receives $2,400 per "
                        "month, has $1,500 in "
                        "countable resources, and "
                        "needs nursing home care."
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
            "tool_error": None,
            "retry_count": 0,
            "needs_human_review": False,
            "assessment_status": None,
            "assessment_summary": None,
            "next_steps": [],
            "review_status": None,
        },
        config=config,
    )

    assert "__interrupt__" in first

    final = multi_agent_graph.invoke(
        Command(resume="confirm"),
        config=config,
    )

    print("\nAGENT PATH")
    print(final["agent_path"])

    print("\nREVIEW STATUS")
    print(final["review_status"])

    print("\nFINAL RESPONSE")
    print(final["assistant_response"])

    assert final["agent_path"] == [
        "intake_agent",
        "assessment_agent",
        "review_agent",
    ]

    assert final["review_status"] == \
        "approved"

    assert final["assistant_response"]

    print(
        "\nMulti-agent orchestration "
        "test passed."
    )


if __name__ == "__main__":
    run_test()
