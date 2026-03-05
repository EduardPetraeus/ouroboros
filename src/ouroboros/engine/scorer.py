"""Scorer: applies agent output to buggy code and runs tests to determine pass/fail."""

import re
import subprocess
import tempfile
from pathlib import Path


def extract_code(text: str) -> str | None:
    """Extract Python code from agent output.

    Looks for fenced code blocks (```python ... ```) and returns the last one,
    which is typically the final fixed version.
    """
    # Try ```python blocks first
    pattern = r"```python\s*\n(.*?)```"
    matches = re.findall(pattern, text, re.DOTALL)
    if matches:
        return matches[-1].strip()

    # Fallback: generic code blocks
    pattern = r"```\s*\n(.*?)```"
    matches = re.findall(pattern, text, re.DOTALL)
    if matches:
        return matches[-1].strip()

    return None


def score_patch(problem: dict, agent_output: str) -> dict:
    """Score the agent's output by applying it and running the problem's tests.

    Returns a dict with:
        resolved: bool - whether all tests pass
        error: str | None - error description if failed
        test_output: str - raw test output
    """
    fixed_code = extract_code(agent_output)

    if not fixed_code:
        return {
            "resolved": False,
            "error": "No code block found in agent output",
            "test_output": "",
        }

    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)

        # Write the fixed code as the module
        module_file = tmppath / f"{problem['module']}.py"
        module_file.write_text(fixed_code)

        # Write the test file
        test_file = tmppath / f"test_{problem['module']}.py"
        test_file.write_text(problem["test_code"])

        # Run tests
        try:
            result = subprocess.run(
                ["python", "-m", "pytest", str(test_file), "-v", "--tb=short", "--no-header"],
                capture_output=True,
                text=True,
                timeout=30,
                cwd=tmpdir,
            )
        except subprocess.TimeoutExpired:
            return {
                "resolved": False,
                "error": "Test execution timed out (30s)",
                "test_output": "",
            }

        test_output = result.stdout + result.stderr

        if result.returncode == 0:
            return {
                "resolved": True,
                "error": None,
                "test_output": test_output,
            }
        else:
            return {
                "resolved": False,
                "error": "Tests failed",
                "test_output": test_output,
            }
