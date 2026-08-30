import json
import os
from typing import Dict, Any

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()

client = OpenAI(
    api_key=os.getenv("NEBIUS_API_KEY"),
    base_url="https://api.tokenfactory.nebius.com/v1/"
)

MODEL_NAME = "Qwen/Qwen3-30B-A3B-Instruct-2507"


PROFILE_FIELDS = [
    "state",
    "age",
    "monthly_income",
    "countable_resources",
    "care_type",
    "disability_status",
    "texas_resident",
]


def extract_profile_update(
    user_message: str,
    current_profile: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    """
    Extract only profile facts explicitly supplied by the user.

    The function does not determine profile completeness
    or Medicaid eligibility.
    """

    current_profile = current_profile or {}

    system_prompt = """
You extract structured information for SilverGuard,
a Texas Medicaid long-term-care policy assistant.

Extract ONLY information explicitly stated or clearly implied
by the user's message.

Do not guess missing information.

Return valid JSON only.

Allowed fields:

state:
- Use two-letter state abbreviation when known.
- Example: Texas -> "TX"

age:
- Integer age.

monthly_income:
- Monthly gross income as a number.
- Do not calculate or infer a value that was not provided.

countable_resources:
- Resource/assets amount as a number only when the user
  provides an amount that can reasonably be interpreted
  as the relevant resource amount.

care_type:
- "nursing_facility" for nursing home / nursing facility care.
- "hcbs" for home and community-based services.
- Otherwise null.

disability_status:
- true if explicitly stated disabled.
- false if explicitly stated not disabled.
- otherwise null.

texas_resident:
- true if explicitly stated the person lives/resides in Texas.
- false if explicitly stated the person does not live/reside in Texas.
- otherwise null.

IMPORTANT:
Return ONLY fields that the user's current message provides.
Do not copy fields merely because they exist in the current profile.
Do not make Medicaid eligibility decisions.
Do not determine whether information is missing.
"""

    user_prompt = f"""
Current profile:
{json.dumps(current_profile, indent=2)}

New user message:
{user_message}

Return a JSON object containing only profile fields
provided by the new message.
"""

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": system_prompt,
            },
            {
                "role": "user",
                "content": user_prompt,
            },
        ],
        response_format={"type": "json_object"},
        temperature=0,
    )

    content = response.choices[0].message.content
    extracted = json.loads(content)

    # Defensive filtering:
    # Ignore anything the model returns outside our allowed schema.
    return {
        key: value
        for key, value in extracted.items()
        if key in PROFILE_FIELDS and value is not None
    }


def merge_profile(
    current_profile: Dict[str, Any],
    profile_update: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Deterministically merge newly extracted facts
    into the existing profile.
    """

    updated_profile = current_profile.copy()

    for key, value in profile_update.items():
        if value is not None:
            updated_profile[key] = value

    return updated_profile