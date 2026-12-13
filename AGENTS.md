# Repository Guidelines

## Project Structure & Module Organization

This repository is at the proposal stage. `README.md` describes CodePolish, an agentic framework for vulnerability detection and performance optimization; there is no application code, test suite, or asset directory yet. Keep new Python code in a dedicated package directory, such as `codepolish/`, and place corresponding tests in `tests/`. Add benchmarks and sample inputs in clearly named directories only when they are needed, and document their purpose in the README.

## Build, Test, and Development Commands

No build, install, run, lint, or test command is configured yet. When adding the first implementation, include a `pyproject.toml` with dependencies and tool settings, then document exact setup and execution commands in `README.md`. For example, if pytest is adopted, make `python -m pytest` work from the repository root. Do not present a command as supported until its configuration is committed.

## Coding Style & Naming Conventions

The `.gitignore` is Python-oriented, but no formatter or linter is configured. For new Python files, use four-space indentation, `snake_case` for modules and functions, and `PascalCase` for classes. Keep analysis rules and benchmark logic in separate modules so their behavior can be tested independently. If you introduce Ruff or another style tool, commit its configuration and document the invocation.

## Testing Guidelines

There are no tests or coverage thresholds yet. Add tests alongside each new feature under `tests/`, naming files `test_<module>.py` and test functions `test_<behavior>`. Include representative safe and vulnerable inputs for detection rules. For performance changes, record a reproducible benchmark command and baseline results; avoid claims based on a single unrecorded run.

## Commit & Pull Request Guidelines

The Git history contains only `Initial commit`, so there is no established message convention. Use short, imperative subjects that describe the change, such as `Add SQL injection rule`. Pull requests should explain the behavior changed, link a relevant issue when one exists, and include test or benchmark evidence. Update the README when setup or user-facing commands change.

## Security & Configuration

Do not commit credentials or local environment files. `.env`, virtual environments, caches, and coverage output are already ignored. Use synthetic or sanitized samples in tests and benchmarks.
