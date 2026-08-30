from tools.rule_registry import (
    get_active_rule_records,
    get_active_rules,
)
from tools.eligibility_match import (
    run_match,
    run_eligibility_match,
)


def run_test():

    rules = get_active_rule_records(
        as_of="2026-08-30"
    )

    print("\nACTIVE RULES")
    print([
        (r["rule_id"], r["version"])
        for r in rules
    ])

    assert len(rules) == 5

    profile = {
        "state": "TX",
        "age": 79,
        "monthly_income": 2400,
        "countable_resources": 1500,
        "care_type": "nursing_facility",
        "disability_status": None,
        "texas_resident": True,
    }

    results = run_match(
        profile=profile,
        rules=rules,
    )

    print("\nDETERMINISTIC RESULTS")

    for result in results:
        print(
            result["rule_id"],
            "->",
            result["status"],
        )

    by_id = {
        result["rule_id"]: result
        for result in results
    }

    assert (
        by_id["TX-LTC-INCOME-IND"]["status"]
        == "appears_satisfied"
    )

    assert (
        by_id["TX-LTC-RESOURCE-IND"]["status"]
        == "appears_satisfied"
    )

    assert (
        by_id["TX-LTC-AGE-DISABILITY"]["status"]
        == "appears_satisfied"
    )

    assert (
        by_id["TX-LTC-RESIDENCY"]["status"]
        == "appears_satisfied"
    )

    assert (
        by_id["TX-LTC-MEDICAL-NECESSITY"]["status"]
        == "human_review_required"
    )

    # Verify LangChain tool wrappers also work.
    tool_rules = get_active_rules.invoke(
        {"as_of": "2026-08-30"}
    )

    tool_results = run_eligibility_match.invoke(
        {
            "profile": profile,
            "rules": tool_rules,
        }
    )

    assert tool_results

    print("\nRules engine test passed.")


if __name__ == "__main__":
    run_test()
