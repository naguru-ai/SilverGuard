from agent.profile_extraction import (
    extract_profile_update,
    merge_profile,
)


def test_initial_extraction():
    message = (
        "My mother is 79, lives in Texas, gets about "
        "$2,400 a month, and we're looking at nursing home care."
    )

    update = extract_profile_update(message)

    print("\nINITIAL EXTRACTION")
    print(update)

    assert update["age"] == 79
    assert update["state"] == "TX"
    assert update["monthly_income"] == 2400
    assert update["care_type"] == "nursing_facility"
    assert update["texas_resident"] is True

    assert "countable_resources" not in update or update["countable_resources"] is None
    assert "disability_status" not in update or update["disability_status"] is None


def test_followup_update():
    current_profile = {
        "state": "TX",
        "age": 79,
        "monthly_income": 2400,
        "care_type": "nursing_facility",
        "texas_resident": True,
    }

    message = "She has about $1,500 in countable resources."

    update = extract_profile_update(
        message,
        current_profile=current_profile,
    )

    print("\nFOLLOW-UP EXTRACTION")
    print(update)

    assert update["countable_resources"] == 1500
    assert "age" not in update
    assert "monthly_income" not in update

    merged = merge_profile(
        current_profile,
        update,
    )

    print("\nMERGED PROFILE")
    print(merged)

    assert merged["age"] == 79
    assert merged["monthly_income"] == 2400
    assert merged["countable_resources"] == 1500


def test_no_guessing():
    message = "I'm trying to figure out whether Medicaid could help my mother."

    update = extract_profile_update(message)

    print("\nNO-GUESSING TEST")
    print(update)

    assert update == {}


if __name__ == "__main__":
    test_initial_extraction()
    test_followup_update()
    test_no_guessing()

    print("\nAll profile extraction tests passed.")
