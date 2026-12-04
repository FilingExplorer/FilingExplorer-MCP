"""Exercise the installed entry point over MCP stdio, as a local host does."""

import os
import sys
from datetime import timedelta

import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from filingexplorer_mcp import __version__


def server_parameters(*, live=False):
    env = {key: value for key, value in os.environ.items() if key.startswith("FILING_EXPLORER_")}
    if not live:
        # Explicitly clear inherited credentials: this test must never call the API.
        env["FILING_EXPLORER_API_TOKEN"] = ""
    return StdioServerParameters(
        command=sys.executable,
        args=["-m", "filingexplorer_mcp"],
        env=env,
    )


async def test_stdio_discovery_and_errors():
    async with stdio_client(server_parameters()) as (read, write):
        async with ClientSession(
            read, write, read_timeout_seconds=timedelta(seconds=15)
        ) as session:
            initialized = await session.initialize()
            assert initialized.serverInfo.name == "filingexplorer"
            assert initialized.serverInfo.version == __version__
            assert "watchlists" in initialized.instructions
            assert "reporting periods" in initialized.instructions[:512]

            listing = await session.list_tools()
            assert len(listing.tools) == 24
            writes = {
                "create_watchlist",
                "update_watchlist",
                "delete_watchlist",
                "add_watchlist_item",
                "update_watchlist_item",
                "delete_watchlist_item",
            }
            overwrites = {
                "update_watchlist",
                "delete_watchlist",
                "update_watchlist_item",
                "delete_watchlist_item",
            }
            for tool in listing.tools:
                assert tool.description
                assert tool.inputSchema["type"] == "object"
                annotations = tool.annotations
                assert annotations.readOnlyHint is (tool.name not in writes)
                assert annotations.destructiveHint is (tool.name in overwrites)
                assert annotations.openWorldHint is ("watchlist" not in tool.name)

            invalid = await session.call_tool("search", {"query": "AAPL", "limit": 0})
            assert invalid.isError
            missing_token = await session.call_tool("get_company_profile", {"company": "AAPL"})
            assert missing_token.isError
            assert "No API token configured" in missing_token.content[0].text


@pytest.mark.live
@pytest.mark.skipif(
    not os.environ.get("FILING_EXPLORER_API_TOKEN"),
    reason="FILING_EXPLORER_API_TOKEN not set",
)
async def test_stdio_live_profile():
    async with stdio_client(server_parameters(live=True)) as (read, write):
        async with ClientSession(
            read, write, read_timeout_seconds=timedelta(seconds=90)
        ) as session:
            await session.initialize()
            result = await session.call_tool("get_company_profile", {"company": "AAPL"})
            assert not result.isError
            assert "cik: 0000320193" in result.content[0].text
