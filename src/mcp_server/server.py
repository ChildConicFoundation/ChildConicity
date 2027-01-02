"""ChildConicity MCP server."""

import sys
import threading
from contextlib import contextmanager, redirect_stdout
from typing import Any

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from src.mcp_server import mcp_pipeline
from src.mcp_server.mcp_preconditions import check_preconditions as run_precondition_checks

_STEP_LOCK = threading.Lock()


@contextmanager
def _readable_errors():
    """The SDK hides the message of any exception that is not a ToolError."""
    try:
        yield
    except Exception as exc:
        raise ToolError(f"{type(exc).__name__}: {exc}") from exc


@contextmanager
def _pipeline_step():
    """Run one writing step at a time, with its progress on stderr.

    Over stdio, stdout carries the protocol, and the pipeline reports with print().
    """
    with _readable_errors(), _STEP_LOCK, redirect_stdout(sys.stderr):
        yield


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

    @server.tool()
    def download_iconicity_ratings(
        project_root: str = ".", force: bool = False
    ) -> dict[str, Any]:
        """Download the iconicity ratings CSV from OSF. An existing file is kept unless force is true."""
        with _pipeline_step():
            return mcp_pipeline.download_iconicity_ratings(project_root, force)

    @server.tool()
    def download_corpora(
        project_root: str = ".",
        corpora: list[str] | None = None,
        force: bool = False,
    ) -> dict[str, Any]:
        """Download TalkBank corpora into Corpora/. Omit corpora to download all of them.

        Credentials come only from CHILDCONICITY_TALKBANK_USER and
        CHILDCONICITY_TALKBANK_PASSWORD in the server environment. Needs Chrome.
        Existing corpora are kept unless force is true.
        """
        with _pipeline_step():
            return mcp_pipeline.download_corpora(project_root, corpora, force)

    @server.tool()
    def normalize_corpora(project_root: str = ".") -> dict[str, Any]:
        """Normalize Corpora/ into Corpora_modified/, replacing what is there.

        Every supported corpus must be in Corpora/. It stops at the first one missing.
        """
        with _pipeline_step():
            return mcp_pipeline.normalize_corpora(project_root)

    @server.tool()
    def analyze_types(
        project_root: str = ".",
        corpora: list[str] | None = None,
        categories: list[str] | None = None,
    ) -> dict[str, Any]:
        """Export grammatical categories by age quarter, replacing the previous export.

        Omit corpora or categories to use all of them. result_file is a JSON
        listing every generated file.
        """
        with _pipeline_step():
            return mcp_pipeline.analyze_types(project_root, corpora, categories)

    @server.tool()
    def export_rated(project_root: str = ".") -> dict[str, Any]:
        """Add iconicity ratings to the types export. Needs a previous analyze_types run."""
        with _pipeline_step():
            return mcp_pipeline.export_rated(project_root)

    return server


def main():
    build_server().run()
