"""Tracker: persists evaluation results as JSON/YAML in generations/."""

import json
from datetime import datetime, timezone
from pathlib import Path

import yaml

from ouroboros.engine.generation import validate_generation_name

REPO_ROOT = Path(__file__).resolve().parents[3]
GENERATIONS_DIR = REPO_ROOT / "generations"


def _genome_hash(genome: dict) -> str:
    """Compute a short hash of the genome for snapshot tracking."""
    import hashlib

    content = json.dumps(genome, sort_keys=True, default=str)
    return hashlib.sha256(content.encode()).hexdigest()[:12]


def save_results(
    generation: str,
    results: list[dict],
    genome: dict,
    parent_generation: str | None = None,
) -> Path:
    """Save evaluation results for a generation."""
    validate_generation_name(generation)
    resolved = sum(1 for r in results if r["resolved"])
    total = len(results)

    data = {
        "generation": generation,
        "parent_generation": parent_generation,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "genome_hash": _genome_hash(genome),
        "summary": {
            "total": total,
            "resolved": resolved,
            "resolve_rate": round(resolved / total, 4) if total > 0 else 0,
            "avg_duration_seconds": round(sum(r["duration_seconds"] for r in results) / total, 2)
            if total > 0
            else 0,
        },
        "config": genome["config"],
        "results": results,
    }

    output_path = GENERATIONS_DIR / f"{generation}.yaml"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(yaml.dump(data, default_flow_style=False, sort_keys=False))

    # Also save raw JSON for programmatic access
    json_path = GENERATIONS_DIR / f"{generation}.json"
    json_path.write_text(json.dumps(data, indent=2, default=str))

    print(f"Results saved to {output_path}")
    return output_path


def load_results(generation: str) -> dict:
    """Load results for a specific generation."""
    validate_generation_name(generation)
    json_path = GENERATIONS_DIR / f"{generation}.json"
    if json_path.exists():
        return json.loads(json_path.read_text())

    yaml_path = GENERATIONS_DIR / f"{generation}.yaml"
    if yaml_path.exists():
        return yaml.safe_load(yaml_path.read_text())

    raise FileNotFoundError(f"No results found for generation {generation}")


def compare_generations(gen_a: str, gen_b: str) -> dict:
    """Compare results between two generations."""
    a = load_results(gen_a)
    b = load_results(gen_b)

    return {
        "gen_a": gen_a,
        "gen_b": gen_b,
        "resolve_rate_a": a["summary"]["resolve_rate"],
        "resolve_rate_b": b["summary"]["resolve_rate"],
        "delta": round(b["summary"]["resolve_rate"] - a["summary"]["resolve_rate"], 4),
        "improved": b["summary"]["resolve_rate"] > a["summary"]["resolve_rate"],
    }
