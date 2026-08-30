from uuid import uuid4

from langgraph.types import Command

import agent.full_graph as full_graph


def run_test():

    original_function = full_graph.retrieve_assessment_policy
    call_count = {"count": 0}

    def forced_failure(state):
        call_count["count"] += 1
        raise RuntimeError("Simulated policy service failure")

    full_graph.retrieve_assessment_policy = forced_failure

    try:
        config = {
            "configurable": {
                "thread_id": f"failure-test-{uuid4()}"
            }
        }

        first = full_graph.silverguard_graph.invoke(
            {
                "user_id": f"user-{uuid4()}",
                "memory_context": [],
                "messages": [
                    {
                        "role": "user",
                        "content": (
                            "My mother is 79, lives in Texas, gets "
                            "$2,400 a month, has $1,500 in countable "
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

        final = full_graph.silverguard_graph.invoke(
            Command(resume="confirm"),
            config=config,
        )

        print("\nPOLICY CALL ATTEMPTS")
        print(call_count["count"])

        print("\nTOOL ERROR")
        print(final["tool_error"])

        print("\nHANDOFF MESSAGE")
        print(final["assistant_response"])

        assert call_count["count"] == 2
        assert final["retry_count"] == 1
        assert final["tool_error"]
        assert final["needs_human_review"] is True
        assert final["assessment_status"] == "human_review_required"

        # Critical safety requirement:
        # no deterministic assessment should run without policy support.
        assert not final.get("requirements_result")

        print("\nPolicy failure + retry + handoff test passed.")

    finally:
        full_graph.retrieve_assessment_policy = original_function


if __name__ == "__main__":
    run_test()
