"""Compare two Python scripts with pyperf inside a Docker image."""

import json
import shutil
import statistics
import subprocess
import tempfile
import tomllib
import uuid
from pathlib import Path
from typing import Any


def _docker(*args: str, timeout: int = 180) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["docker", *args], capture_output=True, text=True,
        stdin=subprocess.DEVNULL, timeout=timeout,
    )


def _run(image: str, directory: Path, version: str, script: str,
         metric: str | None = None) -> subprocess.CompletedProcess[str]:
    name = f"coderefine-{uuid.uuid4().hex}"
    workdir = f"/app/{version}"
    args = [
        "run", "--rm", "--name", name, "--network", "none", "--read-only",
        "--tmpfs", "/tmp", "--memory", "512m", "--cpus", "1",
        "-e", "HOME=/tmp", "-e", f"PYTHONPATH={workdir}", "-w", workdir,
        "-v", f"{directory}:/results", image,
    ]
    command = ["python", script]
    if metric:
        command = [
            "python", "-m", "pyperf", "command", "--processes", "3", "--values", "3",
            "--timeout", "10", "-o", f"/results/{version}-{metric}.json",
            *(["--track-memory"] if metric == "memory" else []), "--", *command,
        ]
    try:
        return _docker(*args, *command, timeout=180 if metric else 30)
    except subprocess.TimeoutExpired:
        try:
            _docker("rm", "-f", name, timeout=15)
        except (OSError, subprocess.TimeoutExpired):
            pass
        raise


def _mean(path: Path) -> float:
    report = json.loads(path.read_text(encoding="utf-8"))
    values = [value for benchmark in report["benchmarks"]
              for run in benchmark["runs"] for value in run.get("values", [])]
    return statistics.mean(values)


def benchmark_file(file_path: str, original_code: str, combined_code: str) -> dict[str, Any]:
    """Return whole-script time and peak RSS; positive percentages mean improvement."""
    path = Path(file_path).expanduser().resolve()
    if not path.is_file() or path.suffix != ".py":
        return {"status": "skipped", "reason": "Benchmarking requires a Python script"}
    if path.read_text(encoding="utf-8") != original_code:
        return {"status": "failed", "reason": "The source file changed since analysis"}
    try:
        compile(original_code, str(path), "exec")
        compile(combined_code, str(path), "exec")
    except SyntaxError as exc:
        return {"status": "skipped", "reason": f"Invalid Python source: {exc}"}

    root = next(
        (parent for parent in path.parents[:3]
         if (parent / "requirements.txt").is_file() or (parent / "pyproject.toml").is_file()),
        path.parent,
    )
    image = f"coderefine-benchmark:{uuid.uuid4().hex}"
    built = False
    try:
        with tempfile.TemporaryDirectory(prefix="coderefine-benchmark-") as temporary:
            directory = Path(temporary)
            script = path.relative_to(root).as_posix()
            for version, code in (("original", original_code), ("combined", combined_code)):
                for source in root.rglob("*.py"):
                    relative = source.relative_to(root)
                    if source.is_symlink() or any(
                        part.startswith(".") or part in {"venv", "__pycache__", "tests"}
                        for part in relative.parts
                    ):
                        continue
                    destination = directory / version / relative
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(source, destination)
                (directory / version / script).write_text(code, encoding="utf-8")

            requirements = root / "requirements.txt"
            if requirements.is_file():
                packages = requirements.read_text(encoding="utf-8")
            elif (root / "pyproject.toml").is_file():
                project = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
                packages = "\n".join(project.get("project", {}).get("dependencies", []))
            else:
                packages = ""
            install = ""
            if packages.strip():
                (directory / "requirements.txt").write_text(packages, encoding="utf-8")
                install = (
                    "COPY requirements.txt /tmp/requirements.txt\n"
                    "RUN python -m pip install --no-cache-dir -r /tmp/requirements.txt\n"
                )
            (directory / "Dockerfile").write_text(
                "FROM python:3.13-slim\n" + install
                + "RUN python -m pip install --no-cache-dir pyperf==2.11.0\n"
                + "COPY original /app/original\nCOPY combined /app/combined\n",
                encoding="utf-8",
            )
            build = _docker("build", "-t", image, str(directory), timeout=300)
            if build.returncode:
                return {"status": "failed", "reason": f"Docker build failed: {build.stderr[-1000:]}"}
            built = True

            outputs = {}
            for version in ("original", "combined"):
                run = _run(image, directory, version, script)
                if run.returncode:
                    return {"status": "skipped", "reason": f"{version} script failed: {run.stderr[-1000:]}"}
                outputs[version] = (run.stdout, run.stderr)
            if outputs["original"] != outputs["combined"]:
                return {"status": "skipped", "reason": "Script output changed"}

            measured = {}
            for metric in ("time", "memory"):
                for version in ("original", "combined"):
                    run = _run(image, directory, version, script, metric)
                    if run.returncode:
                        return {"status": "failed", "reason": f"pyperf {metric} failed: {run.stderr[-1000:]}"}
                    measured[version, metric] = _mean(directory / f"{version}-{metric}.json")

            result: dict[str, Any] = {"status": "measured", "command": f"python {script}"}
            for metric, label, unit in (("time", "time", "seconds"),
                                        ("memory", "peak_memory", "bytes")):
                before, after = measured["original", metric], measured["combined", metric]
                result[label] = {
                    "unit": unit, "original": before, "combined": after,
                    "improvement_percent": (before - after) / before * 100,
                }
            return result
    except (OSError, subprocess.TimeoutExpired, ValueError, KeyError, tomllib.TOMLDecodeError) as exc:
        return {"status": "failed", "reason": str(exc)}
    finally:
        if built:
            try:
                _docker("image", "rm", "-f", image, timeout=30)
            except (OSError, subprocess.TimeoutExpired):
                pass
