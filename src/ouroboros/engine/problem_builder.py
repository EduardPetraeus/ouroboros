"""Problem builder: create new benchmark problems interactively."""

from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[3]
PROBLEMS_DIR = REPO_ROOT / "benchmarks" / "problems"


def get_next_problem_id() -> str:
    """Get the next available problem ID."""
    existing = sorted(PROBLEMS_DIR.iterdir()) if PROBLEMS_DIR.exists() else []
    if not existing:
        return "001"

    last_id = existing[-1].name.split("-")[0]
    return f"{int(last_id) + 1:03d}"


def create_problem(
    problem_id: str,
    slug: str,
    title: str,
    description: str,
    module: str,
    buggy_code: str,
    test_code: str,
    extra_modules: dict[str, str] | None = None,
) -> Path:
    """Create a new benchmark problem directory with all required files."""
    problem_dir = PROBLEMS_DIR / f"{problem_id}-{slug}"
    problem_dir.mkdir(parents=True, exist_ok=True)

    # Write problem.yaml
    meta = {
        "id": problem_id,
        "title": title,
        "description": description,
        "module": module,
    }
    if extra_modules:
        meta["extra_modules"] = list(extra_modules.keys())

    (problem_dir / "problem.yaml").write_text(
        yaml.dump(meta, default_flow_style=False, sort_keys=False)
    )

    # Write buggy code
    (problem_dir / f"{module}.py").write_text(buggy_code)

    # Write test file
    (problem_dir / f"test_{module}.py").write_text(test_code)

    # Write extra modules
    if extra_modules:
        for name, code in extra_modules.items():
            (problem_dir / f"{name}.py").write_text(code)

    print(f"Created problem {problem_id}-{slug} at {problem_dir}")
    return problem_dir


def validate_problem(problem_dir: Path) -> list[str]:
    """Validate a problem directory has all required files.

    Returns list of errors (empty = valid).
    """
    errors = []

    meta_path = problem_dir / "problem.yaml"
    if not meta_path.exists():
        errors.append("Missing problem.yaml")
        return errors

    meta = yaml.safe_load(meta_path.read_text())

    required_fields = ["id", "title", "description", "module"]
    for field in required_fields:
        if field not in meta:
            errors.append(f"Missing field in problem.yaml: {field}")

    if "module" in meta:
        module = meta["module"]
        if not (problem_dir / f"{module}.py").exists():
            errors.append(f"Missing module file: {module}.py")
        if not (problem_dir / f"test_{module}.py").exists():
            errors.append(f"Missing test file: test_{module}.py")

        for extra in meta.get("extra_modules", []):
            if not (problem_dir / f"{extra}.py").exists():
                errors.append(f"Missing extra module: {extra}.py")

    return errors
