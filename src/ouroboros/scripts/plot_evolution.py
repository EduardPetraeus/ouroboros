"""Plot evolution progress from generation JSON files."""

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
GENERATIONS_DIR = REPO_ROOT / "generations"


def plot_evolution(output_path: str = "evolution.png"):
    """Generate evolution progress plot."""
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib required: pip install matplotlib")
        return

    generations = []
    for json_file in sorted(GENERATIONS_DIR.glob("gen-*.json")):
        if "-mutations" in json_file.name:
            continue
        data = json.loads(json_file.read_text())
        generations.append(data)

    if not generations:
        print("No generation data found.")
        return

    names = [g["generation"] for g in generations]
    rates = [g["summary"]["resolve_rate"] * 100 for g in generations]
    totals = [g["summary"]["total"] for g in generations]

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8), height_ratios=[3, 1])

    # Resolve rate
    ax1.plot(names, rates, "o-", color="#2196F3", linewidth=2, markersize=8)
    ax1.fill_between(range(len(names)), rates, alpha=0.1, color="#2196F3")
    ax1.set_ylabel("Resolve Rate (%)")
    ax1.set_title("Ouroboros Evolution Progress")
    ax1.set_ylim(0, 105)
    ax1.grid(True, alpha=0.3)

    for i, rate in enumerate(rates):
        ax1.annotate(
            f"{rate:.0f}%",
            (i, rate),
            textcoords="offset points",
            xytext=(0, 10),
            ha="center",
            fontsize=9,
        )

    # Problem count
    ax2.bar(names, totals, color="#4CAF50", alpha=0.7)
    ax2.set_ylabel("Problems")
    ax2.set_xlabel("Generation")

    plt.tight_layout()
    fig.savefig(output_path, dpi=150, bbox_inches="tight")
    print(f"Plot saved to {output_path}")


if __name__ == "__main__":
    plot_evolution()
