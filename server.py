"""CodeRefine MCP server."""

from typing import Any

from fastmcp import FastMCP

from mcptool_definitions.benchmark import benchmark_file
from mcptool_definitions.optimization import scan_file as scan_optimizations
from mcptool_definitions.refine import run_refinement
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
def benchmark_analysis(file_path: str, original_code: str, combined_code: str) -> dict[str, Any]:
    """Compare runnable Python source versions in an isolated Docker image."""
    return benchmark_file(file_path, original_code, combined_code)


@mcp.tool
def refine_code(file_path: str) -> dict[str, Any]:
    """Run the CodeRefine agent workflow for one source file."""
    return run_refinement(file_path)


if __name__ == "__main__":
    mcp.run()
