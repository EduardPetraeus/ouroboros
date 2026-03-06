"""Sandbox: scoring backends for isolated code execution."""

import os
import subprocess
import tempfile
from pathlib import Path
from typing import Protocol


class ScoringBackend(Protocol):
    """Protocol for scoring backends that run tests against fixed code."""

    def run_scoring(
        self,
        module_name: str,
        fixed_code: str,
        test_code: str,
        extra_modules: dict[str, str] | None = None,
        timeout: int = 30,
    ) -> dict: ...


class TempDirBackend:
    """Run tests in a temporary directory (default, no Docker needed)."""

    def run_scoring(
        self,
        module_name: str,
        fixed_code: str,
        test_code: str,
        extra_modules: dict[str, str] | None = None,
        timeout: int = 30,
    ) -> dict:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmppath = Path(tmpdir)

            (tmppath / f"{module_name}.py").write_text(fixed_code)
            (tmppath / f"test_{module_name}.py").write_text(test_code)

            if extra_modules:
                for name, code in extra_modules.items():
                    (tmppath / f"{name}.py").write_text(code)

            safe_env = {
                "PATH": "/usr/bin:/usr/local/bin",
                "HOME": tmpdir,
                "TMPDIR": tmpdir,
                "LANG": os.environ.get("LANG", "en_US.UTF-8"),
            }
            if "VIRTUAL_ENV" in os.environ:
                venv = os.environ["VIRTUAL_ENV"]
                safe_env["VIRTUAL_ENV"] = venv
                safe_env["PATH"] = f"{venv}/bin:{safe_env['PATH']}"

            try:
                result = subprocess.run(
                    [
                        "python",
                        "-m",
                        "pytest",
                        f"test_{module_name}.py",
                        "-v",
                        "--tb=short",
                        "--no-header",
                    ],
                    capture_output=True,
                    text=True,
                    timeout=timeout,
                    cwd=tmpdir,
                    env=safe_env,
                )
            except subprocess.TimeoutExpired:
                return {
                    "passed": False,
                    "error": f"Test execution timed out ({timeout}s)",
                    "output": "",
                }

            return {
                "passed": result.returncode == 0,
                "error": None if result.returncode == 0 else "Tests failed",
                "output": result.stdout + result.stderr,
            }


class DockerBackend:
    """Run tests inside a Docker container for full isolation."""

    IMAGE = "ouroboros-scorer:latest"

    def __init__(self):
        if not self._docker_available():
            raise RuntimeError("Docker not available. Install Docker or use TempDirBackend.")

    @staticmethod
    def _docker_available() -> bool:
        try:
            result = subprocess.run(
                ["docker", "info"],
                capture_output=True,
                timeout=5,
            )
            return result.returncode == 0
        except (FileNotFoundError, subprocess.TimeoutExpired):
            return False

    def run_scoring(
        self,
        module_name: str,
        fixed_code: str,
        test_code: str,
        extra_modules: dict[str, str] | None = None,
        timeout: int = 30,
    ) -> dict:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmppath = Path(tmpdir)

            (tmppath / f"{module_name}.py").write_text(fixed_code)
            (tmppath / f"test_{module_name}.py").write_text(test_code)

            if extra_modules:
                for name, code in extra_modules.items():
                    (tmppath / f"{name}.py").write_text(code)

            try:
                result = subprocess.run(
                    [
                        "docker",
                        "run",
                        "--rm",
                        "--network=none",
                        "--memory=256m",
                        "--cpus=1",
                        "-v",
                        f"{tmpdir}:/work:ro",
                        "-w",
                        "/work",
                        self.IMAGE,
                        "python",
                        "-m",
                        "pytest",
                        f"test_{module_name}.py",
                        "-v",
                        "--tb=short",
                        "--no-header",
                    ],
                    capture_output=True,
                    text=True,
                    timeout=timeout + 10,
                )
            except subprocess.TimeoutExpired:
                return {
                    "passed": False,
                    "error": f"Docker test execution timed out ({timeout}s)",
                    "output": "",
                }

            return {
                "passed": result.returncode == 0,
                "error": None if result.returncode == 0 else "Tests failed",
                "output": result.stdout + result.stderr,
            }


def get_scoring_backend(use_docker: bool = False) -> TempDirBackend | DockerBackend:
    """Get the appropriate scoring backend."""
    if use_docker:
        return DockerBackend()
    return TempDirBackend()
