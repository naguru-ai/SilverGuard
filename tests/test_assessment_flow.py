from agent.assessment_flow import (
    retrieve_assessment_policy,
    load_assessment_rules,
    run_assessment_checks,
)


def run_test():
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
        "policy_supported": False,
        "active_rules": [],
        "requirements_result": None,
    }

    state.update(retrieve_assessment_policy(state))

    print("\nPOLICY SUPPORTED")
    print(state["policy_supported"])

    assert state["policy_supported"] is True
    assert state["retrieved_policy"]

    state.update(load_assessment_rules(state))

    print("\nACTIVE RULE COUNT")
    print(len(state["active_rules"]))

    assert len(state["active_rules"]) == 5

    state.update(run_assessment_checks(state))

    print("\nREQUIREMENT RESULTS")

    for result in state["requirements_result"]:
        print(result["rule_id"], "->", result["status"])

    assert state["requirements_result"]

    print("\nAssessment flow test passed.")


if __name__ == "__main__":
    run_test()
