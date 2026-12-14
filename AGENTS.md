# Repository Guidelines

## Project Structure & Module Organization

`server.py` is the FastMCP entry point. It registers `refine_code`, `vulnerability_analysis`, `optimization_analysis`, and `benchmark_analysis`; all four are TODO stubs. `.codex/agents/` contains placeholder agent files (`vulnerability.toml`, `optimziation.toml`, and `benchmark.toml`). The spelling `optimziation.toml` is the current filename. `.agents/skills/` has matching `vulnerability/`, `optimization/`, and `benchmark/` directories, each with an empty `SKILL.md`. Keep future analysis logic separate from tool registration, and add tests under `tests/` when behavior is implemented.

## Main Agent Workflow

The main agent receives a file path from the `refine_code` MCP tool and passes that path to the vulnerability and optimization agents. The vulnerability agent returns proposed changes with each potential vulnerability and its seriousness. The optimization agent returns proposed changes with each potential optimization and its bang for buck.

The main agent passes the file path and both agents' outputs to the benchmark agent. The benchmark agent applies and measures each candidate change, then returns the change with its resulting security level and measured performance gain. The main agent sends these results through `refine_code` to the system that invoked CodeRefine.

## Build, Test, and Development Commands

There is no dependency manifest, build script, or configured test command. With FastMCP installed in your Python environment, run `python server.py` from the repository root to start the MCP server over stdio. `python -m py_compile server.py` checks syntax without starting the server. Document any dependency installation or test commands when their configuration is added.

## Coding Style & Naming Conventions

Use four-space indentation and `snake_case` for Python functions and modules. Keep tool names aligned with the three functions in `server.py`. Add concise tool docstrings because FastMCP exposes them as tool descriptions. No formatter or linter is configured; commit its configuration before requiring it in reviews.

## Testing Guidelines

There are no tests or coverage thresholds yet. When implementing a tool, add `tests/test_<module>.py` with `test_<behavior>` cases. Use synthetic safe and vulnerable inputs for security rules. Record benchmark commands, inputs, and baseline results for performance claims.

## Commit & Pull Request Guidelines

History is short and has no strict message convention. Use concise, imperative subjects such as `Add vulnerability tool tests`. Pull requests should describe the behavior changed, link a relevant issue when one exists, and include test or benchmark evidence. Update `README.md` when setup or user-facing commands change.

## Security & Configuration

Do not commit credentials or local environment files. `.env`, virtual environments, caches, and coverage output are ignored. Use synthetic or sanitized samples in tests and benchmarks.
