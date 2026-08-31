from agents.intake_agent import intake_agent
from agents.assessment_agent import assessment_agent


def test_intake_agent():

    state = {
        "messages": [
            {
                "role": "user",
                "content": (
                    "My mother is 79, lives in Texas, receives "
                    "$2,400 per month, and needs nursing home care."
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
    }

    result = intake_agent.run(state)

    assert result["age"] == 79
    assert result["state"] == "TX"
    assert (
        result["next_action"]
        == "ask_missing_information"
    )

    print("Intake Agent passed.")


def test_assessment_agent():

    state = {
        "state": "TX",
        "age": 79,
        "monthly_income": 2400,
        "countable_resources": 1500,
        "care_type": "nursing_facility",
        "disability_status": None,
        "texas_resident": True,
        "profile_confirmed": True,
        "retrieved_policy": [],
        "active_rules": [],
        "requirements_result": None,
    }

    result = assessment_agent.run(state)

    assert result["policy_supported"] is True
    assert result["active_rules"]
    assert result["requirements_result"]
    assert (
        result["assessment_status"]
        == "human_review_required"
    )

    print("Assessment Agent passed.")


if __name__ == "__main__":
    test_intake_agent()
    test_assessment_agent()

    print("\nSpecialized agent tests passed.")
