import asyncio
import os
import sys

import pytest

pytest.importorskip("mcp", reason="needs the optional mcp extra")

from mcp import Client, StdioServerParameters, stdio_client

from src.mcp_server.server import build_server

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def call_tool(name, **arguments):
    async def session():
        async with Client(build_server()) as client:
            return await client.call_tool(name, arguments)

    return asyncio.run(session())


def error_text(result):
    assert result.is_error
    return result.content[0].text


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


def test_list_corpora_returns_the_processed_folders(tmp_path):
    for name in ("Post", "Brent"):
        (tmp_path / "Corpora_modified" / name).mkdir(parents=True)

    result = call_tool("list_corpora", project_root=str(tmp_path))

    assert not result.is_error
    assert result.structured_content == {
        "processed_root": str(tmp_path / "Corpora_modified"),
        "corpora": ["Brent", "Post"],
    }


def test_missing_folders_are_named_in_the_error(tmp_path):
    missing_root = tmp_path / "nowhere"

    assert str(tmp_path / "Corpora_modified") in error_text(
        call_tool("list_corpora", project_root=str(tmp_path))
    )
    assert f"Project root not found: {missing_root}" in error_text(
        call_tool("list_corpora", project_root=str(missing_root))
    )
