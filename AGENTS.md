# CodeRefine Main Agent

The main agent receives a file path from `refine_code`. Spawn the vulnerability and optimization agents with that path and wait for their results. Each agent follows its own configuration and skill.

Read the original source and combine the agents' safe changes into one complete source file without editing the original. If an agent fails or the changes cannot be merged confidently, return the original code and report the reason while keeping available findings. If the result is plausibly runnable as `python script.py` without arguments, input, credentials, or external services, spawn the benchmark agent with the file path, original code, and combined code. The benchmark agent follows its own skill. Otherwise, skip benchmarking and report why. Never execute target code on the host or invent measurements.

Return JSON to the calling `refine_code` tool with `file_path`, `combined_code`, `vulnerability` (the complete vulnerability agent result), `optimization` (the complete optimization agent result), and `benchmark` (the complete benchmark result, or `{"status":"skipped","reason":"..."}`). Do not call `refine_code` from the main agent.
