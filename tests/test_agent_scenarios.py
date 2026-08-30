from uuid import uuid4

from langgraph.types import Command

from agent.full_graph import silverguard_graph


def config():
    return {
        "configurable": {
            "thread_id": f"scenario-{uuid4()}"
        }
    }


def base_input(message):
    return {
        "user_id": f"user-{uuid4()}",
        "memory_context": [],
        "messages": [
            {
                "role": "user",
                "content": message,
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
    }


def complete_case(message):
    cfg = config()

    first = silverguard_graph.invoke(
        base_input(message),
        config=cfg,
    )

    assert "__interrupt__" in first

    return silverguard_graph.invoke(
        Command(resume="confirm"),
        config=cfg,
    )


def test_income_above_limit():
    result = complete_case(
        "My mother is 79, lives in Texas, has $1,500 "
        "in countable resources, receives $3,200 per month, "
        "and needs nursing home care."
    )

    assert result["assessment_status"] == "appears_not_satisfied"

    print("Income-above-limit scenario passed.")


def test_resources_above_limit():
    result = complete_case(
        "My mother is 79, lives in Texas, receives $2,400 "
        "per month, has $5,000 in countable resources, "
        "and needs nursing home care."
    )

    assert result["assessment_status"] == "appears_not_satisfied"

    print("Resources-above-limit scenario passed.")


def test_under_65_missing_disability():
    cfg = config()

    result = silverguard_graph.invoke(
        base_input(
            "My mother is 60, lives in Texas, receives $2,400 "
            "per month, has $1,500 in countable resources, "
            "and needs nursing home care."
        ),
        config=cfg,
    )

    assert "disability_status" in result["missing_fields"]
    assert result["next_action"] == "ask_missing_information"

    print("Under-65 missing-disability scenario passed.")


def test_out_of_state():
    cfg = config()

    result = silverguard_graph.invoke(
        base_input(
            "My mother is 79, lives in California, receives "
            "$2,400 per month, has $1,500 in countable resources, "
            "and needs nursing home care."
        ),
        config=cfg,
    )

    assert result["next_action"] == "handle_profile_error"
    assert result["profile_errors"]

    print("Out-of-state scenario passed.")


if __name__ == "__main__":
    test_income_above_limit()
    test_resources_above_limit()
    test_under_65_missing_disability()
    test_out_of_state()

    print("\nAll core scenario tests passed.")
