import json
from datetime import date
from pathlib import Path
from typing import Any, Dict, List

from langchain_core.tools import tool


RULE_FILE = Path(
    "policy_rules/approved/texas_ltc_rules.json"
)


def get_active_rule_records(
    as_of: str | None = None,
) -> List[Dict[str, Any]]:
    """
    Deterministically return approved rules active on a date.
    """

    as_of_date = date.fromisoformat(
        as_of or date.today().isoformat()
    )

    data = json.loads(RULE_FILE.read_text())

    active_rules = []

    for rule in data["rules"]:

        if rule.get("status") != "active":
            continue

        if not rule.get("human_approved"):
            continue

        effective_from = date.fromisoformat(
            rule["effective_from"]
        )

        effective_to = rule.get("effective_to")

        if effective_from > as_of_date:
            continue

        if (
            effective_to is not None
            and date.fromisoformat(effective_to) < as_of_date
        ):
            continue

        active_rules.append(rule)

    return active_rules


@tool
def get_active_rules(
    as_of: str | None = None,
) -> List[Dict[str, Any]]:
    """
    Get approved executable Texas Medicaid LTC rules
    active on the requested date.
    """

    return get_active_rule_records(as_of=as_of)
