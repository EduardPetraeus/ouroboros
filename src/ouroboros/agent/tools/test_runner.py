"""Test runner: executes test suites and parses results."""

import subprocess
import tempfile
from pathlib import Path


def run_tests(code: str, test_code: str, module_name: str = "module") -> dict:
    """Run tests against code in an isolated temp directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)

        (tmppath / f"{module_name}.py").write_text(code)
        test_file = tmppath / f"test_{module_name}.py"
        test_file.write_text(test_code)

        result = subprocess.run(
            ["python", "-m", "pytest", str(test_file), "-v", "--tb=short"],
            capture_output=True,
            text=True,
            timeout=30,
            cwd=tmpdir,
        )

        return {
            "passed": result.returncode == 0,
            "exit_code": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
        }
