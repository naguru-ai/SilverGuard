import json
from pathlib import Path

from agent.trace_service import (
    TRACE_FILE,
    write_assessment_trace,
)


def run_test():

    state = {
        "user_id": "trace-test-user",
        "state": "TX",
        "age": 79,
        "monthly_income": 2400,
        "countable_resources": 1500,
        "care_type": "nursing_facility",
        "disability_status": None,
        "texas_resident": True,
        "profile_confirmed": True,

        "requirements_result": [
            {
                "rule_id": "TX-LTC-RESOURCE-IND",
                "rule_version": 1,
                "status": "appears_satisfied",
                "profile_value": 1500,
                "rule_value": 2000,
            }
        ],

        "retrieved_policy": [],
        "tool_error": None,
        "retry_count": 0,
        "needs_human_review": True,
        "assessment_status": "human_review_required",
        "next_steps": [
            "Obtain review for medical necessity."
        ],
    }

    trace = write_assessment_trace(
        state,
        outcome_type="test",
    )

    assert trace["git_commit"]
    assert trace["profile"]["age"] == 79
    assert trace["rules_executed"][0]["rule_version"] == 1
    assert trace["assessment_status"] == "human_review_required"

    last_line = TRACE_FILE.read_text().strip().splitlines()[-1]
    saved = json.loads(last_line)

    assert saved["assessment_id"]
    assert saved["git_commit"]

    print("\nTRACE RECORD")
    print(json.dumps(saved, indent=2))

    print("\nDecision-lineage trace test passed.")


if __name__ == "__main__":
    run_test()
