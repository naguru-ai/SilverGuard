from agent.profile_routing import decide_profile_next_action
from agent.followup_questions import build_missing_information_question


def test_missing_information_route():
    state = {
        "missing_fields": ["countable_resources"],
        "profile_errors": [],
    }

    route = decide_profile_next_action(state)

    assert route["next_action"] == "ask_missing_information"

    question = build_missing_information_question(state)

    assert "countable resources" in question.lower()


def test_error_route():
    state = {
        "missing_fields": [],
        "profile_errors": ["Age must be between 0 and 120."],
    }

    route = decide_profile_next_action(state)

    assert route["next_action"] == "handle_profile_error"


def test_complete_profile_route():
    state = {
        "missing_fields": [],
        "profile_errors": [],
    }

    route = decide_profile_next_action(state)

    assert route["next_action"] == "confirm_profile"


if __name__ == "__main__":
    test_missing_information_route()
    test_error_route()
    test_complete_profile_route()

    print("All profile flow tests passed.")
