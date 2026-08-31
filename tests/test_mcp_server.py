import asyncio
import sys

from mcp import Client, StdioServerParameters


async def run_test():

    server = StdioServerParameters(
        command=sys.executable,
        args=[
            "-m",
            "mcp_server.server",
        ],
    )

    async with Client(server) as client:

        print("\nMCP SERVER")
        print(client.server_info)

        # -----------------------------
        # Tool discovery
        # -----------------------------

        tools_result = await client.list_tools()

        tool_names = [
            tool.name
            for tool in tools_result.tools
        ]

        print("\nDISCOVERED MCP TOOLS")
        print(tool_names)

        assert "search_policy" in tool_names
        assert "get_active_rules" in tool_names

        # -----------------------------
        # Policy search through MCP
        # -----------------------------

        policy_result = await client.call_tool(
            "search_policy",
            {
                "question": (
                    "What is the Texas Medicaid "
                    "resource limit for one person?"
                )
            },
        )

        print("\nPOLICY MCP RESULT ERROR?")
        print(policy_result.is_error)

        assert policy_result.is_error is False

        policy_payload = policy_result.structured_content
        policy = policy_payload.get("result", policy_payload)

        print("\nPOLICY STRUCTURED RESULT")
        print(policy)

        assert policy
        assert policy["supported"] is True
        assert policy["reranked_matches"]

        # -----------------------------
        # Rule lookup through MCP
        # -----------------------------

        rules_result = await client.call_tool(
            "get_active_rules",
            {
                "as_of": "2026-08-30"
            },
        )

        print("\nRULE MCP RESULT ERROR?")
        print(rules_result.is_error)

        assert rules_result.is_error is False

        rules_raw = rules_result.structured_content
        rules_payload = rules_raw.get("result", rules_raw)

        print("\nRULE STRUCTURED RESULT")
        print(rules_payload)

        assert rules_payload

        print(
            "\nMCP discovery + invocation test passed."
        )


if __name__ == "__main__":
    asyncio.run(run_test())
