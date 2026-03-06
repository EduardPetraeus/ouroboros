"""Genome diff: compare genomes between generations."""

import difflib
import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
GENERATIONS_DIR = REPO_ROOT / "generations"


def diff_generations(gen_a: str, gen_b: str) -> list[dict]:
    """Compare mutation logs between two generations.

    Returns a list of file changes between gen_a and gen_b.
    """
    changes = []

    # Collect all mutation files between gen_a and gen_b
    a_num = int(gen_a.split("-")[1])
    b_num = int(gen_b.split("-")[1])

    for num in range(a_num + 1, b_num + 1):
        gen_name = f"gen-{num:03d}"
        mut_path = GENERATIONS_DIR / f"{gen_name}-mutations.json"
        if mut_path.exists():
            data = json.loads(mut_path.read_text())
            for filepath, status in data.get("mutations", {}).items():
                changes.append(
                    {
                        "generation": gen_name,
                        "file": filepath,
                        "status": status,
                        "delta": data.get("delta", 0),
                    }
                )

    return changes


def format_diff(changes: list[dict]) -> str:
    """Format changes into a readable string."""
    if not changes:
        return "No changes found between generations."

    lines = []
    for change in changes:
        delta = change["delta"] * 100
        lines.append(f"[{change['generation']}] {change['file']} ({delta:+.1f}%)")

    return "\n".join(lines)


def diff_text(text_a: str, text_b: str, label_a: str = "a", label_b: str = "b") -> str:
    """Generate a unified diff between two text strings."""
    diff = difflib.unified_diff(
        text_a.splitlines(keepends=True),
        text_b.splitlines(keepends=True),
        fromfile=label_a,
        tofile=label_b,
    )
    return "".join(diff)
