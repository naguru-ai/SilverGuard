from tools.rule_registry import get_active_rule_records
from tools.eligibility_match import run_match
from agent.assessment_aggregation import aggregate_assessment
from agent.assessment_explanation import generate_assessment_explanation


def run_test():

    profile = {
        "state": "TX",
        "age": 79,
        "monthly_income": 2400,
        "countable_resources": 1500,
        "care_type": "nursing_facility",
        "disability_status": None,
        "texas_resident": True,
    }

    rules = get_active_rule_records(
        as_of="2026-08-30"
    )

    requirements = run_match(
        profile=profile,
        rules=rules,
    )

    aggregate = aggregate_assessment(
        requirements
    )

    print("\nOVERALL STATUS")
    print(aggregate["assessment_status"])

    print("\nNEXT STEPS")
    for step in aggregate["next_steps"]:
        print("-", step)

    assert (
        aggregate["assessment_status"]
        == "human_review_required"
    )

    assert aggregate["needs_human_review"] is True

    explanation = generate_assessment_explanation(
        assessment_status=aggregate["assessment_status"],
        requirements=requirements,
        next_steps=aggregate["next_steps"],
    )

    print("\nUSER-FACING EXPLANATION")
    print(explanation)

    assert explanation

    print("\nAssessment output test passed.")


if __name__ == "__main__":
    run_test()
