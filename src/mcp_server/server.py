"""ChildConicity MCP server."""

from contextlib import contextmanager
from typing import Any

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from src.mcp_server import mcp_pipeline
from src.mcp_server.mcp_preconditions import check_preconditions as run_precondition_checks


@contextmanager
def _readable_errors():
    """The SDK hides the message of any exception that is not a ToolError."""
    try:
        yield
    except Exception as exc:
        raise ToolError(f"{type(exc).__name__}: {exc}") from exc


def build_server():
    server = MCPServer("childconicity")

    @server.tool()
    def check_preconditions(project_root: str = ".") -> dict[str, Any]:
        """Verify ratings, processed corpora, types output, and plot libraries before an analysis run."""
        return run_precondition_checks(project_root)

    @server.tool()
    def list_corpora(project_root: str = ".") -> dict[str, Any]:
        """List the normalized corpora in Corpora_modified/ that an analysis can use."""
        with _readable_errors():
            return mcp_pipeline.list_corpora(project_root)

    return server


def main():
    build_server().run()
