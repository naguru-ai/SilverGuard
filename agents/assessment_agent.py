from typing import Any, Dict

from agent.assessment_aggregation import (
    aggregate_assessment,
)
from mcp_client.policy_client import (
    fetch_policy_and_rules,
)
from tools.eligibility_match import run_match


ASSESSMENT_POLICY_QUESTION = (
    "What are the Texas Medicaid long-term-care requirements "
    "for income, countable resources, age or disability, "
    "Texas residency, and medical necessity?"
)


class AssessmentAgent:
    """
    Specialized policy and eligibility assessment agent.

    MCP responsibility:
        Retrieve authoritative policy evidence and approved
        executable rules through the SilverGuard MCP server.

    Deterministic responsibility:
        Execute rules and aggregate the assessment locally.
    """

    name = "assessment_agent"

    def run(
        self,
        state: Dict[str, Any],
    ) -> Dict[str, Any]:

        if not state.get("profile_confirmed"):
            raise ValueError(
                "Assessment Agent requires a confirmed profile."
            )

        # ---------------------------------
        # MCP tool access with one retry
        # ---------------------------------

        mcp_result = None
        last_error = None

        for attempt in range(2):
            try:
                mcp_result = fetch_policy_and_rules(
                    question=ASSESSMENT_POLICY_QUESTION,
                )

                retry_count = attempt
                break

            except Exception as exc:
                last_error = str(exc)

        if mcp_result is None:
            return {
                "retrieved_policy": [],
                "policy_supported": False,
                "active_rules": [],
                "tool_error": last_error,
                "retry_count": 1,
                "needs_human_review": True,
                "assessment_status":
                    "human_review_required",
                "next_action": "human_handoff",
            }

        policy = mcp_result["policy"]
        rules = mcp_result["rules"]

        if not policy.get("supported"):
            return {
                "retrieved_policy":
                    policy.get(
                        "reranked_matches",
                        [],
                    ),
                "policy_supported": False,
                "active_rules": rules,
                "tool_error": None,
                "retry_count": retry_count,
                "needs_human_review": True,
                "assessment_status":
                    "human_review_required",
                "next_action": "human_handoff",
            }

        # ---------------------------------
        # Deterministic local execution
        # ---------------------------------

        profile = {
            "state": state.get("state"),
            "age": state.get("age"),
            "monthly_income":
                state.get("monthly_income"),
            "countable_resources":
                state.get("countable_resources"),
            "care_type":
                state.get("care_type"),
            "disability_status":
                state.get("disability_status"),
            "texas_resident":
                state.get("texas_resident"),
        }

        requirements = run_match(
            profile=profile,
            rules=rules,
        )

        aggregate = aggregate_assessment(
            requirements
        )

        return {
            "retrieved_policy":
                policy.get(
                    "reranked_matches",
                    [],
                ),
            "policy_supported": True,
            "active_rules": rules,
            "requirements_result": requirements,
            "tool_error": None,
            "retry_count": retry_count,
            **aggregate,
            "next_action": "review_assessment",
        }


assessment_agent = AssessmentAgent()
