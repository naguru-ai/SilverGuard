from typing import Any, Dict, List


def aggregate_assessment(
    requirements: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """
    Deterministically aggregate requirement-level results
    into a preliminary assessment status.
    """

    statuses = {
        item["status"]
        for item in requirements
    }

    if "appears_not_satisfied" in statuses:
        assessment_status = "appears_not_satisfied"

    elif "more_information_needed" in statuses:
        assessment_status = "more_information_needed"

    elif "human_review_required" in statuses:
        assessment_status = "human_review_required"

    else:
        assessment_status = "appears_satisfied"

    needs_human_review = (
        "human_review_required" in statuses
    )

    next_steps = []

    for item in requirements:

        if item["status"] == "appears_not_satisfied":
            next_steps.append(
                f"Review the requirement: {item['requirement']}."
            )

        elif item["status"] == "more_information_needed":
            next_steps.append(
                f"Provide more information for: {item['requirement']}."
            )

        elif item["status"] == "human_review_required":
            next_steps.append(
                f"Obtain human or official review for: "
                f"{item['requirement']}."
            )

    return {
        "assessment_status": assessment_status,
        "needs_human_review": needs_human_review,
        "next_steps": next_steps,
    }
