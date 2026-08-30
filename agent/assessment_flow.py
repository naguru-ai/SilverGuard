from typing import Dict, Any

from tools.policy_search import search_policy_evidence
from tools.rule_registry import get_active_rule_records
from tools.eligibility_match import run_match


def build_profile_from_state(state: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "state": state.get("state"),
        "age": state.get("age"),
        "monthly_income": state.get("monthly_income"),
        "countable_resources": state.get("countable_resources"),
        "care_type": state.get("care_type"),
        "disability_status": state.get("disability_status"),
        "texas_resident": state.get("texas_resident"),
    }


def retrieve_assessment_policy(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Retrieve authoritative policy evidence for the
    requirements used in the assessment.
    """

    question = (
        "What are the Texas Medicaid long-term-care requirements "
        "for income, countable resources, age or disability, "
        "Texas residency, and medical necessity?"
    )

    result = search_policy_evidence(question)

    return {
        "retrieved_policy": result.get("reranked_matches", []),
        "policy_supported": result.get("supported", False),
    }


def load_assessment_rules(
    state: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Load exact approved executable rules.
    """

    rules = get_active_rule_records(
        as_of="2026-08-30"
    )

    return {
        "active_rules": rules
    }


def run_assessment_checks(
    state: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Deterministically evaluate the confirmed profile
    against the approved rules.
    """

    if not state.get("profile_confirmed"):
        raise ValueError(
            "Profile must be confirmed before assessment."
        )

    profile = build_profile_from_state(state)

    rules = state.get("active_rules", [])

    results = run_match(
        profile=profile,
        rules=rules,
    )

    return {
        "requirements_result": results
    }
