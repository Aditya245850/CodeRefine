"""Find potential Python optimizations without running source code."""

import json
import subprocess
import sys
from pathlib import Path
from typing import Any


def scan_file(file_path: str) -> dict[str, Any]:
    """Return Ruff PERF, C4, and FURB findings for one Python file."""
    path = Path(file_path).expanduser().resolve()
    if not path.is_file():
        raise ValueError(f"Not a file: {file_path}")
    if path.suffix != ".py":
        raise ValueError(f"Not a Python file: {file_path}")

    try:
        completed = subprocess.run(
            [
                sys.executable,
                "-m",
                "ruff",
                "check",
                "--isolated",
                "--select",
                "PERF,C4,FURB",
                "--output-format",
                "json",
                "--stdin-filename",
                str(path),
                "-",
            ],
            input=path.read_text(encoding="utf-8"),
            capture_output=True,
            text=True,
            timeout=120,
        )
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError("Ruff analysis timed out after 120 seconds") from exc

    if completed.returncode not in (0, 1) or not completed.stdout.strip():
        detail = completed.stderr.strip() or f"exit code {completed.returncode}"
        raise RuntimeError(f"Ruff analysis failed: {detail}")

    try:
        report = json.loads(completed.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError("Ruff returned invalid JSON") from exc

    results = []
    for finding in report:
        start = finding["location"]
        end = finding["end_location"]
        results.append(
            {
                "check_id": finding["code"],
                "path": str(path),
                "start": {"line": start["row"], "col": start["column"]},
                "end": {"line": end["row"], "col": end["column"]},
                "message": finding["message"],
            }
        )
    return {"results": results}
