# Repository Guidelines

## Project Structure & Module Organization

`server.py` is the FastMCP entry point. It registers `refine_code`, `vulnerability_analysis`, `optimization_analysis`, and `benchmark_analysis`; only `vulnerability_analysis` is implemented. `mcptool_definitions/vulnerability.py` runs Semgrep separately from tool registration. `.codex/agents/` contains `vulnerability.toml` and placeholder agent files (`optimziation.toml` and `benchmark.toml`). The spelling `optimziation.toml` is the current filename. `.agents/skills/vulnerability/SKILL.md` defines the vulnerability workflow; the optimization and benchmark skills are placeholders. Keep future analysis logic separate from tool registration, and add tests under `tests/` when behavior is implemented.

## Main Agent Workflow

The main agent receives a file path from the `refine_code` MCP tool, spawns the vulnerability and optimization agents, and passes that path to each agent. The vulnerability agent calls `vulnerability_analysis` and returns matching `severities` and `proposed_changes` dictionaries keyed by finding identifier. The optimization agent returns proposed changes with each potential optimization and its bang for buck.

After receiving results from both agents, the main agent passes the file path and both agents' outputs to the benchmark agent. The benchmark agent applies and measures each candidate change, then returns the change with its resulting security level and measured performance gain. The main agent sends these results through `refine_code` to the system that invoked CodeRefine.

## Build, Test, and Development Commands

Install dependencies with `.venv/bin/python -m pip install -r requirements.txt` after creating a virtual environment. Run `.venv/bin/python server.py` from the repository root to start the MCP server over stdio. Run `python3 -m py_compile server.py mcptool_definitions/vulnerability.py` for syntax checks.

## Coding Style & Naming Conventions

Use four-space indentation and `snake_case` for Python functions and modules. Keep tool names aligned with the three functions in `server.py`. Add concise tool docstrings because FastMCP exposes them as tool descriptions. No formatter or linter is configured; commit its configuration before requiring it in reviews.

## Testing Guidelines

There are no tests or coverage thresholds yet. When adding tests, use `tests/test_<module>.py` with `test_<behavior>` cases. Use synthetic safe and vulnerable inputs for security rules. Record benchmark commands, inputs, and baseline results for performance claims.

## Commit & Pull Request Guidelines

History is short and has no strict message convention. Use concise, imperative subjects such as `Add vulnerability tool tests`. Pull requests should describe the behavior changed, link a relevant issue when one exists, and include test or benchmark evidence. Update `README.md` when setup or user-facing commands change.

## Security & Configuration

Do not commit credentials or local environment files. `.env`, virtual environments, caches, and coverage output are ignored. Use synthetic or sanitized samples in tests and benchmarks.
