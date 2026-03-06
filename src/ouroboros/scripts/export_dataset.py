"""Export all generation data as a standardized JSON dataset."""

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
GENERATIONS_DIR = REPO_ROOT / "generations"


def export_dataset(output_path: str = "ouroboros-dataset.json"):
    """Export all generations as a single JSON dataset."""
    generations = []
    mutations = []

    if not GENERATIONS_DIR.exists():
        print("No generation data found.")
        return

    for json_file in sorted(GENERATIONS_DIR.glob("gen-*.json")):
        if "-mutations" in json_file.name:
            data = json.loads(json_file.read_text())
            mutations.append(data)
        else:
            data = json.loads(json_file.read_text())
            generations.append(data)

    dataset = {
        "schema_version": "1.0",
        "project": "ouroboros",
        "total_generations": len(generations),
        "generations": generations,
        "mutations": mutations,
    }

    if generations:
        first_rate = generations[0]["summary"]["resolve_rate"]
        last_rate = generations[-1]["summary"]["resolve_rate"]
        dataset["summary"] = {
            "initial_resolve_rate": first_rate,
            "final_resolve_rate": last_rate,
            "improvement": round(last_rate - first_rate, 4),
        }

    Path(output_path).write_text(json.dumps(dataset, indent=2, default=str))
    print(f"Dataset exported: {len(generations)} generations to {output_path}")


if __name__ == "__main__":
    export_dataset()
