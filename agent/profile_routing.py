from typing import Dict, Any


def decide_profile_next_action(state: Dict[str, Any]) -> Dict[str, str]:
    """Deterministically decide what happens after profile validation."""

    if state.get("profile_errors"):
        return {"next_action": "handle_profile_error"}

    if state.get("missing_fields"):
        return {"next_action": "ask_missing_information"}

    return {"next_action": "confirm_profile"}
