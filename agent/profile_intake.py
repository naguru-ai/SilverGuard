from typing import Dict, Any

from agent.profile_extraction import (
    extract_profile_update,
    merge_profile,
)
from tools.profile_validation import validate_profile


PROFILE_FIELDS = [
    "state",
    "age",
    "monthly_income",
    "countable_resources",
    "care_type",
    "disability_status",
    "texas_resident",
]


def get_current_profile(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Build the current structured profile from LangGraph state.
    """

    return {
        field: state.get(field)
        for field in PROFILE_FIELDS
    }


def get_latest_user_message(state: Dict[str, Any]) -> str:
    """
    Return the most recent user message from state.
    """

    messages = state.get("messages", [])

    for message in reversed(messages):
        if message.get("role") == "user":
            return message.get("content", "")

    raise ValueError("No user message found in state.")


def process_profile_message(
    state: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Process the latest user message and return
    profile-related LangGraph state updates.
    """

    current_profile = get_current_profile(state)

    user_message = get_latest_user_message(state)

    profile_update = extract_profile_update(
        user_message=user_message,
        current_profile=current_profile,
    )

    updated_profile = merge_profile(
        current_profile=current_profile,
        profile_update=profile_update,
    )

    validation = validate_profile(updated_profile)

    state_update = {
        **updated_profile,
        "missing_fields": validation["missing_fields"],
        "profile_errors": validation["profile_errors"],
    }

    return state_update
