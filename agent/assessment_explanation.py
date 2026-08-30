import json
import os
from typing import Any, Dict, List

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv(".env")

client = OpenAI(
    api_key=os.getenv("NEBIUS_API_KEY"),
    base_url="https://api.tokenfactory.nebius.com/v1/",
)

MODEL_NAME = "Qwen/Qwen3-30B-A3B-Instruct-2507"


def generate_assessment_explanation(
    assessment_status: str,
    requirements: List[Dict[str, Any]],
    next_steps: List[str],
) -> str:
    """
    Explain deterministic SilverGuard results without
    changing or re-evaluating them.
    """

    prompt = f"""
You are SilverGuard, a Texas Medicaid long-term-care policy assistant.

Explain the preliminary eligibility match assessment below
in concise, plain language.

IMPORTANT RULES:
- Treat the supplied requirement results as authoritative.
- Do NOT recalculate or reinterpret them.
- Do NOT change any requirement status.
- Do NOT say the person is officially eligible or approved.
- Clearly distinguish satisfied requirements, failed requirements,
  missing information, and human-review requirements.
- Mention that Texas HHSC makes the official eligibility determination.
- Keep the answer concise.

Overall preliminary assessment status:
{assessment_status}

Requirement results:
{json.dumps(requirements, indent=2)}

Next steps:
{json.dumps(next_steps, indent=2)}
"""

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
        temperature=0,
    )

    return response.choices[0].message.content
