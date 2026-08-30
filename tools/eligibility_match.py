from typing import Any, Dict, List

from langchain_core.tools import tool


SATISFIED = "appears_satisfied"
NOT_SATISFIED = "appears_not_satisfied"
MORE_INFO = "more_information_needed"
HUMAN_REVIEW = "human_review_required"


def evaluate_rule(
    profile: Dict[str, Any],
    rule: Dict[str, Any],
) -> Dict[str, Any]:

    rule_type = rule["rule_type"]

    result = {
        "rule_id": rule["rule_id"],
        "rule_version": rule["version"],
        "requirement": rule["name"],
        "status": None,
        "profile_value": None,
        "rule_value": rule.get("value"),
    }

    if rule_type == "numeric_max":
        attribute = rule["attribute"]
        value = profile.get(attribute)

        result["profile_value"] = value

        if value is None:
            result["status"] = MORE_INFO
        elif value <= rule["value"]:
            result["status"] = SATISFIED
        else:
            result["status"] = NOT_SATISFIED

    elif rule_type == "boolean_true":
        attribute = rule["attribute"]
        value = profile.get(attribute)

        result["profile_value"] = value

        if value is None:
            result["status"] = MORE_INFO
        elif value is True:
            result["status"] = SATISFIED
        else:
            result["status"] = NOT_SATISFIED

    elif rule_type == "age_or_disability":
        age = profile.get("age")
        disability = profile.get("disability_status")

        result["profile_value"] = {
            "age": age,
            "disability_status": disability,
        }

        if age is None:
            result["status"] = MORE_INFO

        elif age >= 65:
            result["status"] = SATISFIED

        elif disability is None:
            result["status"] = MORE_INFO

        elif disability is True:
            result["status"] = SATISFIED

        else:
            result["status"] = NOT_SATISFIED

    elif rule_type == "external_review":
        result["status"] = HUMAN_REVIEW

    else:
        raise ValueError(
            f"Unsupported rule type: {rule_type}"
        )

    return result


def run_match(
    profile: Dict[str, Any],
    rules: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:

    return [
        evaluate_rule(profile, rule)
        for rule in rules
    ]


@tool
def run_eligibility_match(
    profile: Dict[str, Any],
    rules: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """
    Deterministically compare a confirmed profile
    against approved executable rules.
    """

    return run_match(
        profile=profile,
        rules=rules,
    )
