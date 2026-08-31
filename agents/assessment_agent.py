from typing import Any, Dict

from agent.assessment_flow import (
    retrieve_assessment_policy,
    load_assessment_rules,
    run_assessment_checks,
)
from agent.assessment_aggregation import (
    aggregate_assessment,
)


class AssessmentAgent:
    """
    Specialized policy and eligibility assessment agent.

    AI responsibility:
        Policy retrieval/reranking.

    Deterministic responsibility:
        Approved rules, calculations, and aggregation.
    """

    name = "assessment_agent"

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:

        if not state.get("profile_confirmed"):
            raise ValueError(
                "Assessment Agent requires a confirmed profile."
            )

        working_state = dict(state)

        # Policy retrieval with one retry.
        last_error = None
        policy_update = None

        for attempt in range(2):
            try:
                policy_update = (
                    retrieve_assessment_policy(
                        working_state
                    )
                )

                policy_update["retry_count"] = attempt
                policy_update["tool_error"] = None
                break

            except Exception as exc:
                last_error = str(exc)

        if policy_update is None:
            return {
                "retrieved_policy": [],
                "policy_supported": False,
                "tool_error": last_error,
                "retry_count": 1,
                "needs_human_review": True,
                "assessment_status":
                    "human_review_required",
                "next_action": "human_handoff",
            }

        working_state.update(policy_update)

        if not working_state.get(
            "policy_supported"
        ):
            return {
                **policy_update,
                "needs_human_review": True,
                "assessment_status":
                    "human_review_required",
                "next_action": "human_handoff",
            }

        rules_update = load_assessment_rules(
            working_state
        )
        working_state.update(rules_update)

        checks_update = run_assessment_checks(
            working_state
        )
        working_state.update(checks_update)

        aggregate_update = aggregate_assessment(
            working_state["requirements_result"]
        )

        return {
            **policy_update,
            **rules_update,
            **checks_update,
            **aggregate_update,
            "next_action": "review_assessment",
        }


assessment_agent = AssessmentAgent()
