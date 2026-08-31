import json
import os
from typing import Any, Dict

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv(".env")

client = OpenAI(
    api_key=os.getenv("NEBIUS_API_KEY"),
    base_url="https://api.tokenfactory.nebius.com/v1/",
)

MODEL_NAME = "Qwen/Qwen3-30B-A3B-Instruct-2507"


class ReviewAgent:
    """
    Independent safety and consistency reviewer.

    The Review Agent may flag an assessment for human review,
    but it may NOT modify deterministic requirement results.
    """

    name = "review_agent"

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:

        if not state.get("profile_confirmed"):
            return {
                "review_status": "human_review_required",
                "review_notes": [
                    "Profile was not confirmed."
                ],
            }

        if not state.get("policy_supported"):
            return {
                "review_status": "human_review_required",
                "review_notes": [
                    "Authoritative policy support is missing."
                ],
            }

        if not state.get("requirements_result"):
            return {
                "review_status": "human_review_required",
                "review_notes": [
                    "Requirement results are missing."
                ],
            }

        review_payload = {
            "assessment_status": state.get(
                "assessment_status"
            ),
            "requirements": state.get(
                "requirements_result"
            ),
            "next_steps": state.get("next_steps", []),
            "assessment_summary": state.get(
                "assessment_summary"
            ),
        }

        prompt = f"""
You are the independent Review Agent for SilverGuard,
a Texas Medicaid long-term-care assessment system.

Review the completed preliminary assessment for internal
consistency and safe communication.

The deterministic requirement results are authoritative.
You MUST NOT recalculate them or change them.

Check whether:
1. The overall assessment is consistent with the requirement results.
2. The explanation does not claim official Medicaid eligibility or approval.
3. Human-review requirements are clearly disclosed.
4. Failed or unresolved requirements are not represented as satisfied.
5. The explanation and next steps are consistent with the structured results.

Return JSON only:

{{
  "review_status": "approved" or "human_review_required",
  "review_notes": ["brief note", "..."]
}}

Assessment:
{json.dumps(review_payload, indent=2, default=str)}
"""

        try:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                response_format={
                    "type": "json_object"
                },
                temperature=0,
            )

            result = json.loads(
                response.choices[0].message.content
            )

            review_status = result.get(
                "review_status"
            )

            if review_status not in {
                "approved",
                "human_review_required",
            }:
                raise ValueError(
                    "Invalid review status."
                )

            return {
                "review_status": review_status,
                "review_notes": result.get(
                    "review_notes",
                    [],
                ),
            }

        except Exception as exc:
            # Review failure itself must fail safely.
            return {
                "review_status": "human_review_required",
                "review_notes": [
                    f"Review Agent failed safely: {exc}"
                ],
            }


review_agent = ReviewAgent()
