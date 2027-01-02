import asyncio
import os
import sys

import pytest

pytest.importorskip("mcp", reason="needs the optional mcp extra")

from mcp import Client, StdioServerParameters, stdio_client

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_stdio_client_can_list_and_call_check_preconditions(tmp_path):
    async def session():
        server = StdioServerParameters(
            command=sys.executable,
            args=["-m", "src.mcp_server"],
            cwd=PROJECT_ROOT,
        )
        async with Client(stdio_client(server), read_timeout_seconds=60) as client:
            tools = await client.list_tools()
            report = await client.call_tool(
                "check_preconditions", {"project_root": str(tmp_path)}
            )
            return [tool.name for tool in tools.tools], report

    names, report = asyncio.run(session())

    assert "check_preconditions" in names
    assert not report.is_error
    assert report.structured_content["project_root"] == str(tmp_path.resolve())
    assert report.structured_content["ready_for"]["types"] is False
