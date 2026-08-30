from tools.profile_validation import validate_profile


def test_complete_profile():
    profile = {
        "state": "TX",
        "age": 79,
        "monthly_income": 2400,
        "countable_resources": 1500,
        "care_type": "nursing_facility",
        "disability_status": None,
        "texas_resident": True,
    }

    result = validate_profile(profile)

    assert result["missing_fields"] == []
    assert result["profile_errors"] == []


def test_incomplete_profile():
    profile = {
        "state": "TX",
        "age": 79,
        "monthly_income": 2400,
        "countable_resources": None,
        "care_type": "nursing_facility",
        "disability_status": None,
        "texas_resident": True,
    }

    result = validate_profile(profile)

    assert result["missing_fields"] == ["countable_resources"]
    assert result["profile_errors"] == []


def test_under_65_requires_disability_status():
    profile = {
        "state": "TX",
        "age": 60,
        "monthly_income": 2400,
        "countable_resources": 1500,
        "care_type": "nursing_facility",
        "disability_status": None,
        "texas_resident": True,
    }

    result = validate_profile(profile)

    assert result["missing_fields"] == ["disability_status"]
    assert result["profile_errors"] == []


def test_invalid_profile():
    profile = {
        "state": "CA",
        "age": -5,
        "monthly_income": -100,
        "countable_resources": -50,
        "care_type": "assisted_living",
        "disability_status": None,
        "texas_resident": False,
    }

    result = validate_profile(profile)

    assert result["missing_fields"] == []

    assert "Age must be between 0 and 120." in result["profile_errors"]
    assert "Monthly income cannot be negative." in result["profile_errors"]
    assert "Countable resources cannot be negative." in result["profile_errors"]
    assert "Care type must be 'nursing_facility' or 'hcbs'." in result["profile_errors"]
    assert "SilverGuard currently supports Texas only." in result["profile_errors"]


if __name__ == "__main__":
    test_complete_profile()
    test_incomplete_profile()
    test_under_65_requires_disability_status()
    test_invalid_profile()

    print("All profile validation tests passed.")