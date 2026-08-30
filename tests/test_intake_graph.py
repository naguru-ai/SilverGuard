from agent.intake_graph import intake_graph


def test_missing_information_path():
    initial_state = {
        "messages": [
            {
                "role": "user",
                "content": (
                    "My mother is 79, lives in Texas, gets about "
                    "$2,400 a month, and we're looking at nursing home care."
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
    }

    result = intake_graph.invoke(initial_state)

    print("\nGRAPH RESULT")
    print(result)

    assert result["state"] == "TX"
    assert result["age"] == 79
    assert result["monthly_income"] == 2400
    assert result["missing_fields"] == ["countable_resources"]
    assert result["next_action"] == "ask_missing_information"
    assert "countable resources" in result["assistant_response"].lower()


if __name__ == "__main__":
    test_missing_information_path()
    print("\nLangGraph intake workflow passed.")
