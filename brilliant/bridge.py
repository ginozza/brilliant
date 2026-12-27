"""Brilliant MCP server. No filesystem parameters, network calls or mutation tools."""

from pathlib import Path

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

from .retrieval import detail, recall

server = FastMCP("brilliant", log_level="WARNING")
home = Path.home() / ".brilliant"
readonly = ToolAnnotations(
    readOnlyHint=True, destructiveHint=False, openWorldHint=False, idempotentHint=True
)


@server.tool(annotations=readonly)
def brilliant_context(query: str) -> str:
    """Find a Brilliant workflow, roles, steps, tools and reference using task keywords. Omit secrets and private data."""
    return recall(home, query)


@server.tool(annotations=readonly)
def brilliant_skill(name: str, section: int = 1) -> str:
    """Read one page of a recommended built-in skill, only if more detail is needed."""
    return detail(home, name, section)


if __name__ == "__main__":
    # Import native runtimes before the stdio reader starts its background thread.
    from .semantic import engine

    try:
        engine()
    except (ImportError, OSError, ValueError):
        pass
    server.run(transport="stdio")
