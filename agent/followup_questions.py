from typing import Dict, Any


FIELD_QUESTIONS = {
    "state": "What state does the person currently live in?",
    "age": "How old is the person?",
    "monthly_income": "What is the person's approximate gross monthly income?",
    "countable_resources": "What is the approximate amount of the person's countable resources or assets?",
    "care_type": "Are you looking at nursing facility care or home and community-based services?",
    "disability_status": "Has the person been determined to have a disability?",
    "texas_resident": "Is the person currently a Texas resident?",
}


def build_missing_information_question(state: Dict[str, Any]) -> str:
    """Ask for the first missing profile field."""

    missing_fields = state.get("missing_fields", [])

    if not missing_fields:
        return ""

    field = missing_fields[0]

    return FIELD_QUESTIONS.get(
        field,
        f"Please provide the missing information for: {field}."
    )
