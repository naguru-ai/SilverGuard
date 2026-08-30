from typing import Dict, Any, List


VALID_CARE_TYPES = {
    "nursing_facility",
    "hcbs",
}


def validate_profile(profile: Dict[str, Any]) -> Dict[str, List[str]]:
    """
    Deterministically validate a structured SilverGuard user profile.
    """

    missing_fields = []
    profile_errors = []

    # Required fields
    required_fields = [
        "state",
        "age",
        "monthly_income",
        "countable_resources",
        "care_type",
        "texas_resident",
    ]

    for field in required_fields:
        if profile.get(field) is None:
            missing_fields.append(field)

    # Conditional field
    age = profile.get("age")

    if age is not None and 0 <= age < 65:
        if profile.get("disability_status") is None:
            missing_fields.append("disability_status")

    # Validate age
    if age is not None:
        if age < 0 or age > 120:
            profile_errors.append(
                "Age must be between 0 and 120."
            )

    # Validate income
    monthly_income = profile.get("monthly_income")

    if monthly_income is not None and monthly_income < 0:
        profile_errors.append(
            "Monthly income cannot be negative."
        )

    # Validate resources
    countable_resources = profile.get("countable_resources")

    if countable_resources is not None and countable_resources < 0:
        profile_errors.append(
            "Countable resources cannot be negative."
        )

    # Validate care type
    care_type = profile.get("care_type")

    if (
        care_type is not None
        and care_type not in VALID_CARE_TYPES
    ):
        profile_errors.append(
            "Care type must be 'nursing_facility' or 'hcbs'."
        )

    # Week 3 scope is Texas only
    state = profile.get("state")

    if state is not None and state != "TX":
        profile_errors.append(
            "SilverGuard currently supports Texas only."
        )

    return {
        "missing_fields": missing_fields,
        "profile_errors": profile_errors,
    }