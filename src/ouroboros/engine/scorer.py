"""Scorer: applies agent output to buggy code and runs tests to determine pass/fail."""

import ast
import re
import subprocess
import tempfile
from pathlib import Path

# Imports that indicate potentially dangerous code from LLM output
_DANGEROUS_MODULES = frozenset(
    {
        "os",
        "subprocess",
        "sys",
        "shutil",
        "socket",
        "http",
        "urllib",
        "requests",
        "ctypes",
        "importlib",
        "code",
        "codeop",
        "compileall",
        "multiprocessing",
        "signal",
        "webbrowser",
        "ftplib",
        "smtplib",
        "xmlrpc",
        "pickle",
        "shelve",
        "marshal",
    }
)

_MODULE_NAME_PATTERN = re.compile(r"^[a-z_][a-z0-9_]*$")


def _validate_module_name(name: str) -> None:
    """Validate module name is a safe Python identifier."""
    if not _MODULE_NAME_PATTERN.match(name):
        raise ValueError(f"Invalid module name: {name!r}")


def _check_code_safety(code: str) -> str | None:
    """Basic AST-based safety check on LLM-generated code.

    Returns an error message if dangerous patterns are found, None if OK.
    This is defense-in-depth, not a sandbox replacement.
    """
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return None  # Let pytest handle syntax errors

    for node in ast.walk(tree):
        # Check imports
        if isinstance(node, ast.Import):
            for alias in node.names:
                top_module = alias.name.split(".")[0]
                if top_module in _DANGEROUS_MODULES:
                    return f"Dangerous import blocked: {alias.name}"
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                top_module = node.module.split(".")[0]
                if top_module in _DANGEROUS_MODULES:
                    return f"Dangerous import blocked: {node.module}"
        # Check __import__, eval, exec calls
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name):
                if node.func.id in ("__import__", "eval", "exec", "compile"):
                    return f"Dangerous builtin blocked: {node.func.id}()"

    return None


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

    # Validate module name to prevent path traversal
    module_name = problem["module"]
    try:
        _validate_module_name(module_name)
    except ValueError as e:
        return {
            "resolved": False,
            "error": str(e),
            "test_output": "",
        }

    # Safety check on LLM-generated code
    safety_error = _check_code_safety(fixed_code)
    if safety_error:
        return {
            "resolved": False,
            "error": f"Code safety check failed: {safety_error}",
            "test_output": "",
        }

    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)

        # Write the fixed code as the module
        module_file = tmppath / f"{module_name}.py"
        module_file.write_text(fixed_code)

        # Write extra modules (for multi-file problems)
        for extra_name, extra_code in problem.get("extra_modules", {}).items():
            (tmppath / f"{extra_name}.py").write_text(extra_code)

        # Write the test file
        test_file = tmppath / f"test_{module_name}.py"
        test_file.write_text(problem["test_code"])

        # Run tests with stripped environment for defense-in-depth
        import os

        safe_env = {
            "PATH": "/usr/bin:/usr/local/bin",
            "HOME": tmpdir,
            "TMPDIR": tmpdir,
            "LANG": os.environ.get("LANG", "en_US.UTF-8"),
        }
        # Preserve virtualenv if active
        if "VIRTUAL_ENV" in os.environ:
            venv = os.environ["VIRTUAL_ENV"]
            safe_env["VIRTUAL_ENV"] = venv
            safe_env["PATH"] = f"{venv}/bin:{safe_env['PATH']}"

        try:
            result = subprocess.run(
                ["python", "-m", "pytest", str(test_file), "-v", "--tb=short", "--no-header"],
                capture_output=True,
                text=True,
                timeout=30,
                cwd=tmpdir,
                env=safe_env,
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
