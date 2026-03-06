"""Analyzer: identifies failure patterns across evaluation results."""

from ouroboros.engine.tracker import load_results


def analyze_failures(generation: str) -> dict:
    """Analyze failure patterns for a generation's results."""
    data = load_results(generation)
    results = data["results"]

    failures = [r for r in results if not r["resolved"]]
    successes = [r for r in results if r["resolved"]]

    error_categories = {}
    for f in failures:
        error = f.get("error", "unknown")
        error_categories.setdefault(error, []).append(f["problem_id"])

    return {
        "generation": generation,
        "total": len(results),
        "resolved": len(successes),
        "failed": len(failures),
        "error_categories": error_categories,
        "failure_ids": [f["problem_id"] for f in failures],
        "avg_duration_resolved": (
            round(sum(r["duration_seconds"] for r in successes) / len(successes), 2)
            if successes
            else None
        ),
        "avg_duration_failed": (
            round(sum(r["duration_seconds"] for r in failures) / len(failures), 2)
            if failures
            else None
        ),
    }


def format_analysis(analysis: dict) -> str:
    """Format analysis as readable text for the mutation prompt."""
    lines = [
        f"Generation: {analysis['generation']}",
        f"Resolve rate: {analysis['resolved']}/{analysis['total']}",
        "",
        "Error categories:",
    ]

    for error, problem_ids in analysis["error_categories"].items():
        lines.append(f"  - {error}: {', '.join(problem_ids)}")

    if analysis["avg_duration_resolved"]:
        lines.append(f"\nAvg duration (resolved): {analysis['avg_duration_resolved']}s")
    if analysis["avg_duration_failed"]:
        lines.append(f"Avg duration (failed): {analysis['avg_duration_failed']}s")

    return "\n".join(lines)
