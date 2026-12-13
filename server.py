"""CodePolish MCP server."""

from fastmcp import FastMCP


mcp = FastMCP("CodePolish")


@mcp.tool
def vulnerability_analysis() -> None:
    """TODO: Analyze code for vulnerabilities."""
    pass


@mcp.tool
def optimization_analysis() -> None:
    """TODO: Analyze code for optimization opportunities."""
    pass


@mcp.tool
def benchmark_analysis() -> None:
    """TODO: Benchmark candidate changes."""
    pass


if __name__ == "__main__":
    mcp.run()
