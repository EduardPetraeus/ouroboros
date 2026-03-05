"""Generation: git tag management and genome snapshots."""

import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]


def tag_generation(generation: str, message: str | None = None) -> None:
    """Create a git tag for a generation. Skips if tag already exists."""
    existing = list_generations()
    if generation in existing:
        print(f"Tag {generation} already exists, skipping")
        return

    tag_msg = message or f"Generation {generation}"
    subprocess.run(
        ["git", "tag", "-a", generation, "-m", tag_msg],
        cwd=REPO_ROOT,
        check=True,
        capture_output=True,
    )
    print(f"Tagged {generation}")


def list_generations() -> list[str]:
    """List all generation tags."""
    result = subprocess.run(
        ["git", "tag", "-l", "gen-*"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    tags = [t.strip() for t in result.stdout.strip().split("\n") if t.strip()]
    return sorted(tags)


def get_current_generation() -> str | None:
    """Get the most recent generation tag."""
    generations = list_generations()
    return generations[-1] if generations else None
