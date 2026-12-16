---
name: optimization
description: Analyze a Python file using the optimization_analysis MCP tool and return rated Ruff findings, independent analysis, and patched code.
---

# Optimization analysis

1. Take the file path supplied by the main agent. Call `optimization_analysis` once with that exact path as `file_path`, and read the complete source file. Do not execute, test, or benchmark the source code.
2. Review each Ruff `PERF`, `C4`, and `FURB` finding in `results`. Use its `check_id`, `path`, `start.line`, `start.col`, `end`, and `message` to assess the change in context. Include only findings with a plausible performance benefit in `bottlenecks`; ignore style-only suggestions. Lint findings are candidates, not measured bottlenecks or proof of a speedup.
3. Independently inspect the source for potential CPU costs, algorithmic complexity, repeated or blocking I/O, network calls, and database queries or latency that Ruff may miss. Store concrete, file-specific opportunities in a separate `independent_analysis` dictionary. Do not infer measured latency or gains from source alone, and do not duplicate Ruff findings.
4. Key `bottlenecks` by `"<check_id> at <path>:<line>:<column>"` and `independent_analysis` by `"source-review/<category> at <path>:<line>:<column>"`. For each entry in either dictionary, provide `reason`, `proposed_change`, `bang_for_buck`, and `applied`. Use `high`, `medium`, or `low` for bang for buck based on likely benefit, ease of implementation, and behavioral risk. Explain the rating in `reason`; do not claim measured gains.
5. Create `patched_code` as a complete copy of the source with only confidently safe changes from either dictionary applied. Keep `applied` false for any candidate left unchanged and explain why in its `reason`. Reconcile overlapping changes and preserve unrelated code, formatting, and behavior as far as possible. Do not edit the source file or write a patch to disk.
6. Return `{"file_path": "<supplied path>", "patched_code": "<complete patched file contents>", "bottlenecks": {...}, "independent_analysis": {...}}` to the main agent. If there are no performance candidates, return the original file contents as `patched_code` and both dictionaries empty. If the tool fails, report the failure rather than returning an empty result.
