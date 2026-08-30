from agent.profile_intake import process_profile_message


def test_initial_intake():
    state = {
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
    }

    result = process_profile_message(state)

    print("\nINTAKE RESULT")
    print(result)

    assert result["state"] == "TX"
    assert result["age"] == 79
    assert result["monthly_income"] == 2400
    assert result["care_type"] == "nursing_facility"
    assert result["texas_resident"] is True

    assert result["countable_resources"] is None

    assert result["missing_fields"] == [
        "countable_resources"
    ]

    assert result["profile_errors"] == []


if __name__ == "__main__":
    test_initial_intake()

    print("\nProfile intake test passed.")
