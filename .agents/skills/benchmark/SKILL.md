---
name: benchmark
description: Benchmark original and combined runnable Python scripts in Docker.
---

# Benchmark analysis

1. Receive `file_path`, `original_code`, and `combined_code` from the main agent. Do not edit the source file or execute either version on the host.
2. Call `benchmark_analysis` once with those three exact values. The tool prepares a Dockerfile that installs dependencies during the image build, checks both scripts with `python script.py`, and measures execution time and peak process RSS with pyperf when their output and exit status match.
3. Return the tool's complete result to the main agent. Preserve `skipped` and `failed` statuses and their reasons. Do not invent performance gains when measurements are unavailable.
