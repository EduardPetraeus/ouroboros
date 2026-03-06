"""MCP server: exposes ouroboros tools via Model Context Protocol."""

try:
    from fastmcp import FastMCP
except ImportError:
    raise SystemExit("fastmcp required for MCP server. Install with: pip install fastmcp")

import json

mcp = FastMCP("ouroboros", description="Self-improving coding agent")


@mcp.tool()
def evolve(
    generations: int = 5,
    target: str = "mini",
    start_gen: str | None = None,
    backend: str = "claude-cli",
    model: str | None = None,
) -> str:
    """Run evolution cycles to improve the agent."""
    from ouroboros.engine.evolve import evolve as run_evolve

    history = run_evolve(
        num_generations=generations,
        target=target,
        start_gen=start_gen,
        backend_name=backend,
        model=model,
    )

    return json.dumps(history, indent=2, default=str)


@mcp.tool()
def evaluate(
    generation: str,
    target: str = "mini",
    max_problems: int | None = None,
) -> str:
    """Evaluate a specific generation against a benchmark."""
    from ouroboros.engine.harness import run

    results = run(generation, target, max_problems)

    resolved = sum(1 for r in results if r["resolved"])
    total = len(results)
    return json.dumps(
        {
            "generation": generation,
            "resolved": resolved,
            "total": total,
            "rate": f"{resolved / total * 100:.0f}%" if total > 0 else "0%",
        }
    )


@mcp.tool()
def lineage() -> str:
    """Get the full evolution lineage as JSON."""
    from ouroboros.engine.lineage import LineageGraph

    graph = LineageGraph()
    return json.dumps(graph.to_dict(), indent=2)


@mcp.tool()
def diff(from_gen: str, to_gen: str) -> str:
    """Show changes between two generations."""
    from ouroboros.engine.genome_diff import diff_generations, format_diff

    changes = diff_generations(from_gen, to_gen)
    return format_diff(changes)


@mcp.tool()
def export_genome(output_path: str = "genome-bundle.yaml") -> str:
    """Export the current genome as a YAML bundle."""
    from ouroboros.engine.genome_bundle import export_genome as do_export

    do_export(output_path)
    return f"Genome exported to {output_path}"


@mcp.tool()
def list_recipes() -> str:
    """List available evolution recipes."""
    from ouroboros.engine.recipes import list_recipes as do_list

    recipes = do_list()
    return json.dumps(recipes)


if __name__ == "__main__":
    mcp.run()
