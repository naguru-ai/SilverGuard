from typing import Any, Dict, List

from mcp.server import MCPServer
from mcp.types import ToolAnnotations

from tools.policy_search import search_policy_evidence
from tools.rule_registry import get_active_rule_records


mcp = MCPServer(
    "SilverGuard Policy Server",
    instructions=(
        "Provides read-only Texas Medicaid policy evidence "
        "and approved executable policy rules."
    ),
)


@mcp.tool(
    title="Search Texas Medicaid policy",
    annotations=ToolAnnotations(
        read_only_hint=True,
        open_world_hint=False,
    ),
)
def search_policy(question: str) -> Dict[str, Any]:
    """
    Search authoritative Texas HHSC Medicaid long-term-care
    policy evidence.
    """

    return search_policy_evidence(question)


@mcp.tool(
    title="Get active Texas Medicaid rules",
    annotations=ToolAnnotations(
        read_only_hint=True,
        open_world_hint=False,
    ),
)
def get_active_rules(
    as_of: str | None = None,
) -> List[Dict[str, Any]]:
    """
    Return approved executable Texas Medicaid LTC rules
    active on the requested date.
    """

    return get_active_rule_records(as_of=as_of)


if __name__ == "__main__":
    mcp.run(transport="stdio")
