"""SWE-bench scorer: scores patches using Docker + repo clone."""

import subprocess
import tempfile
from pathlib import Path


def score_swe_bench_patch(
    problem: dict,
    patch: str,
    docker_image: str = "ouroboros-scorer:latest",
    timeout: int = 120,
) -> dict:
    """Score a SWE-bench patch by applying it to the repo in Docker.

    This requires Docker and network access to clone the repo.
    For unit testing, use mock_score_swe_bench_patch instead.
    """
    repo = problem.get("repo", "")
    base_commit = problem.get("base_commit", "")

    if not repo or not base_commit:
        return {
            "resolved": False,
            "error": "Missing repo or base_commit in problem",
            "test_output": "",
        }

    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)

        # Write patch file
        patch_file = tmppath / "fix.patch"
        patch_file.write_text(patch)

        # Write test patch
        test_patch = problem.get("test_patch", "")
        if test_patch:
            test_patch_file = tmppath / "test.patch"
            test_patch_file.write_text(test_patch)

        try:
            result = subprocess.run(
                [
                    "docker",
                    "run",
                    "--rm",
                    "-v",
                    f"{tmpdir}:/patches:ro",
                    docker_image,
                    "bash",
                    "-c",
                    f"git clone https://github.com/{repo} /work && "
                    f"cd /work && "
                    f"git checkout {base_commit} && "
                    f"git apply /patches/fix.patch && "
                    f"python -m pytest --tb=short -q",
                ],
                capture_output=True,
                text=True,
                timeout=timeout,
            )
        except subprocess.TimeoutExpired:
            return {
                "resolved": False,
                "error": f"Docker scoring timed out ({timeout}s)",
                "test_output": "",
            }

        return {
            "resolved": result.returncode == 0,
            "error": None if result.returncode == 0 else "Tests failed",
            "test_output": result.stdout + result.stderr,
        }


def mock_score_swe_bench_patch(problem: dict, agent_output: str) -> dict:
    """Mock scorer for testing SWE-bench adapter without Docker."""
    from ouroboros.engine.scorer import score_patch

    return score_patch(problem, agent_output)
