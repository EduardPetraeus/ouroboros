"""Report generator: HTML and plot export for evolution results."""

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
GENERATIONS_DIR = REPO_ROOT / "generations"


def generate_html_report(output_path: str | None = None) -> str:
    """Generate an HTML report of evolution history."""
    generations = []
    if GENERATIONS_DIR.exists():
        for json_file in sorted(GENERATIONS_DIR.glob("gen-*.json")):
            if "-mutations" in json_file.name:
                continue
            data = json.loads(json_file.read_text())
            generations.append(data)

    gen_names = [g["generation"] for g in generations]
    rates = [g["summary"]["resolve_rate"] * 100 for g in generations]

    rows = ""
    for name, rate in zip(gen_names, rates):
        rows += f"<tr><td>{name}</td><td>{rate:.1f}%</td></tr>\n"

    html = f"""<!DOCTYPE html>
<html>
<head><title>Ouroboros Evolution Report</title>
<style>
body {{ font-family: system-ui; max-width: 800px; margin: 0 auto; padding: 20px; }}
table {{ border-collapse: collapse; width: 100%; }}
th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
th {{ background-color: #4CAF50; color: white; }}
tr:nth-child(even) {{ background-color: #f2f2f2; }}
</style></head>
<body>
<h1>Ouroboros Evolution Report</h1>
<h2>Resolve Rates</h2>
<table>
<tr><th>Generation</th><th>Resolve Rate</th></tr>
{rows}
</table>
<p>Generated from {len(generations)} generations.</p>
</body></html>"""

    if output_path:
        Path(output_path).write_text(html)

    return html


def generate_evolution_plot(output_path: str = "evolution.png"):
    """Generate a matplotlib plot of evolution progress."""
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib required. Install with: pip install ouroboros-agent[dashboard]")
        return

    generations = []
    if GENERATIONS_DIR.exists():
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

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(names, rates, "o-", linewidth=2, markersize=8)
    ax.set_xlabel("Generation")
    ax.set_ylabel("Resolve Rate (%)")
    ax.set_title("Ouroboros Evolution Progress")
    ax.set_ylim(0, 105)
    ax.grid(True, alpha=0.3)

    for i, (name, rate) in enumerate(zip(names, rates)):
        ax.annotate(
            f"{rate:.0f}%", (i, rate), textcoords="offset points", xytext=(0, 10), ha="center"
        )

    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    print(f"Plot saved to {output_path}")
