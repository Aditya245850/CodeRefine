"""CodeRefine MCP server."""

from typing import Any

from fastmcp import FastMCP

from mcptool_definitions.optimization import scan_file as scan_optimizations
from mcptool_definitions.vulnerability import scan_file


mcp = FastMCP("CodeRefine")


@mcp.tool
def vulnerability_analysis(file_path: str) -> dict[str, Any]:
    """Scan one file with Semgrep and return its security findings."""
    return scan_file(file_path)


@mcp.tool
def optimization_analysis(file_path: str) -> dict[str, Any]:
    """Find potential optimizations in one Python file without running it."""
    return scan_optimizations(file_path)


@mcp.tool
def benchmark_analysis() -> None:
    """TODO: Benchmark candidate changes."""
    pass


@mcp.tool
def refine_code() -> None:
    """TODO: Refine code based on analysis results."""
    pass


if __name__ == "__main__":
    mcp.run()
