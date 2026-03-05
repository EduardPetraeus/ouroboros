"""Test runner: executes test suites and parses results."""

import os
import re
import subprocess
import tempfile
from pathlib import Path

_MODULE_NAME_PATTERN = re.compile(r"^[a-z_][a-z0-9_]*$")


def run_tests(code: str, test_code: str, module_name: str = "module") -> dict:
    """Run tests against code in an isolated temp directory."""
    if not _MODULE_NAME_PATTERN.match(module_name):
        raise ValueError(f"Invalid module name: {module_name!r}")

    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)

        (tmppath / f"{module_name}.py").write_text(code)
        test_file = tmppath / f"test_{module_name}.py"
        test_file.write_text(test_code)

        # Stripped environment for defense-in-depth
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

        result = subprocess.run(
            ["python", "-m", "pytest", str(test_file), "-v", "--tb=short"],
            capture_output=True,
            text=True,
            timeout=30,
            cwd=tmpdir,
            env=safe_env,
        )

        return {
            "passed": result.returncode == 0,
            "exit_code": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
        }
