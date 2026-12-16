"""Launch the Codex main agent and return its structured refinement report."""

import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any


REPOSITORY = Path(__file__).resolve().parent.parent


def run_refinement(file_path: str) -> dict[str, Any]:
    """Run the main agent on an existing file and validate its final report."""
    path = Path(file_path).expanduser().resolve()
    if not path.is_file():
        raise ValueError(f"Not a file: {file_path}")

    with tempfile.TemporaryDirectory(prefix="coderefine-agent-") as temporary:
        answer_path = Path(temporary) / "answer.json"
        try:
            completed = subprocess.run(
                ["codex", "exec", "--ephemeral", "--cd", str(REPOSITORY),
                 "--output-last-message", str(answer_path), "-"],
                input=f"Follow AGENTS.md to refine {path}. Return only the JSON report it specifies.",
                capture_output=True, text=True, timeout=1200,
            )
        except (FileNotFoundError, subprocess.TimeoutExpired) as exc:
            raise RuntimeError(f"Could not run Codex refinement: {exc}") from exc
        if completed.returncode:
            detail = completed.stderr.strip() or completed.stdout.strip()
            raise RuntimeError(f"Codex refinement failed: {detail[-1500:]}")
        try:
            report = json.loads(answer_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise RuntimeError("Codex did not return a valid JSON report") from exc

    required = ("file_path", "combined_code", "vulnerability", "optimization", "benchmark")
    if not isinstance(report, dict) or any(key not in report for key in required):
        raise RuntimeError("Codex returned an incomplete refinement report")
    if report["file_path"] != str(path) or not isinstance(report["combined_code"], str):
        raise RuntimeError("Codex returned a report for the wrong file or invalid code")
    for key in ("vulnerability", "optimization", "benchmark"):
        if not isinstance(report[key], dict):
            raise RuntimeError(f"Codex returned an invalid {key} result")
    return report
