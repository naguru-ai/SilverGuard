import asyncio
import sys
from datetime import date
from typing import Any, Dict

from mcp import Client, StdioServerParameters


def _unwrap(payload):
    if isinstance(payload, dict) and "result" in payload:
        return payload["result"]

    return payload


async def _fetch_policy_and_rules(
    question: str,
    as_of: str,
) -> Dict[str, Any]:

    server = StdioServerParameters(
        command=sys.executable,
        args=[
            "-m",
            "mcp_server.server",
        ],
    )

    async with Client(server) as client:

        policy_result = await client.call_tool(
            "search_policy",
            {
                "question": question,
            },
        )

        if policy_result.is_error:
            raise RuntimeError(
                "MCP search_policy tool failed."
            )

        policy = _unwrap(
            policy_result.structured_content
        )

        rules_result = await client.call_tool(
            "get_active_rules",
            {
                "as_of": as_of,
            },
        )

        if rules_result.is_error:
            raise RuntimeError(
                "MCP get_active_rules tool failed."
            )

        rules = _unwrap(
            rules_result.structured_content
        )

        return {
            "policy": policy,
            "rules": rules,
        }


def fetch_policy_and_rules(
    question: str,
    as_of: str | None = None,
) -> Dict[str, Any]:
    """
    Synchronous SilverGuard wrapper around the MCP
    client/server interaction.
    """

    effective_date = (
        as_of or date.today().isoformat()
    )

    return asyncio.run(
        _fetch_policy_and_rules(
            question=question,
            as_of=effective_date,
        )
    )
