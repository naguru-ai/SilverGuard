from uuid import uuid4

from langgraph.types import Command

from agent.full_graph import silverguard_graph


def run_test():

    config = {
        "configurable": {
            "thread_id": f"edit-test-{uuid4()}"
        }
    }

    first = silverguard_graph.invoke(
        {
            "user_id": f"user-{uuid4()}",
            "memory_context": [],
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "My mother is 79, lives in Texas, receives "
                        "$2,400 per month, has $1,500 in countable "
                        "resources, and needs nursing home care."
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
        },
        config=config,
    )

    assert "__interrupt__" in first

    edited = silverguard_graph.invoke(
        Command(resume="edit"),
        config=config,
    )

    print("\nEDIT RESPONSE")
    print(edited["assistant_response"])

    assert edited["profile_confirmed"] is False
    assert edited["next_action"] == "edit_profile"

    # Critical safety checks:
    assert not edited.get("active_rules")
    assert not edited.get("requirements_result")
    assert edited.get("assessment_status") is None

    print("\nProfile edit safety test passed.")


if __name__ == "__main__":
    run_test()
