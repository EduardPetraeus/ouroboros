"""Mini-benchmark: 5 hand-crafted Python bug-fix problems for Docker-free evaluation."""

from pathlib import Path

import yaml

PROBLEMS_DIR = Path(__file__).resolve().parents[3] / "benchmarks" / "problems"


def load_problems() -> list[dict]:
    """Load all mini-benchmark problems from disk."""
    problems = []

    for problem_dir in sorted(PROBLEMS_DIR.iterdir()):
        if not problem_dir.is_dir():
            continue

        meta_path = problem_dir / "problem.yaml"
        if not meta_path.exists():
            continue

        meta = yaml.safe_load(meta_path.read_text())
        module = meta["module"]

        code_path = problem_dir / f"{module}.py"
        test_path = problem_dir / f"test_{module}.py"

        if not code_path.exists() or not test_path.exists():
            continue

        problem = {
            "id": meta["id"],
            "title": meta["title"],
            "description": meta["description"],
            "module": module,
            "code": code_path.read_text(),
            "test_code": test_path.read_text(),
            "code_file": f"{module}.py",
            "test_file": f"test_{module}.py",
        }

        # Load extra modules for multi-file problems
        extra_modules = {}
        for extra_name in meta.get("extra_modules", []):
            extra_path = problem_dir / f"{extra_name}.py"
            if extra_path.exists():
                extra_modules[extra_name] = extra_path.read_text()
        if extra_modules:
            problem["extra_modules"] = extra_modules

        problems.append(problem)

    return problems
