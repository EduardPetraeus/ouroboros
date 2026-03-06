"""Reproduce: reset genome and re-run evolution for reproducibility testing."""

import json
from pathlib import Path

from ouroboros.engine.genome_bundle import export_genome, import_genome
from ouroboros.engine.evolve import evolve
from ouroboros.engine.tracker import load_results

REPO_ROOT = Path(__file__).resolve().parents[3]


def reproduce(
    start_gen: str = "gen-000",
    generations: int = 5,
    target: str = "mini",
    backend_name: str = "claude-cli",
    model: str | None = None,
    output_dir: str | None = None,
) -> dict:
    """Re-run evolution from a starting point and compare with original results.

    Steps:
    1. Export current genome as backup
    2. Reset genome to start_gen state (if available)
    3. Run evolution
    4. Compare results with original run
    5. Restore original genome
    """
    output_path = Path(output_dir or REPO_ROOT / "results" / "reproduce")
    output_path.mkdir(parents=True, exist_ok=True)

    # Step 1: Backup current genome
    backup_path = str(output_path / "genome-backup.yaml")
    export_genome(backup_path)

    # Step 2: Run evolution
    print(f"\nReproducing evolution from {start_gen} ({generations} generations)...")
    history = evolve(
        num_generations=generations,
        target=target,
        start_gen=start_gen,
        backend_name=backend_name,
        model=model,
    )

    # Step 3: Compare with original
    comparison = {
        "start_gen": start_gen,
        "generations": generations,
        "reproduce_history": history,
    }

    # Try to load original results for comparison
    original_rates = {}
    for entry in history:
        gen = entry["generation"]
        try:
            original = load_results(gen)
            original_rates[gen] = original["summary"]["resolve_rate"]
        except FileNotFoundError:
            pass

    comparison["original_rates"] = original_rates

    # Save comparison
    comp_path = output_path / "comparison.json"
    comp_path.write_text(json.dumps(comparison, indent=2, default=str))
    print(f"\nComparison saved to {comp_path}")

    # Step 4: Restore original genome
    import_genome(backup_path)
    print("Original genome restored.")

    return comparison
