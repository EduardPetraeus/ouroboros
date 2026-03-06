"""Ouroboros CLI: unified command-line interface."""

import argparse
import json
import sys


def cmd_evolve(args):
    """Run evolution cycles."""
    from ouroboros.engine.evolve import evolve

    evolve(
        args.generations,
        args.target,
        args.start_gen,
        args.problems,
        backend_name=args.backend,
        model=args.model,
    )


def cmd_evaluate(args):
    """Run evaluation only (no mutation)."""
    from ouroboros.engine.generation import validate_generation_name
    from ouroboros.engine.harness import run

    validate_generation_name(args.generation)
    results = run(args.generation, args.target, args.problems, args.backend, args.model)

    resolved = sum(1 for r in results if r["resolved"])
    sys.exit(0 if resolved > 0 else 1)


def cmd_diff(args):
    """Show diff between two generations."""
    from ouroboros.engine.lineage import LineageGraph

    graph = LineageGraph()
    chain = graph.get_chain(args.to_gen)

    if args.from_gen:
        start_idx = next((i for i, n in enumerate(chain) if n.generation == args.from_gen), 0)
        chain = chain[start_idx:]

    for node in chain:
        rate_pct = node.resolve_rate * 100
        delta_pct = node.delta * 100
        parent = node.parent or "---"
        print(f"{node.generation}: {rate_pct:.0f}% (delta: {delta_pct:+.1f}%) parent: {parent}")
        if node.mutations:
            for path in node.mutations:
                print(f"  - {path}")


def cmd_lineage(_args):
    """Show full lineage as JSON."""
    from ouroboros.engine.lineage import LineageGraph

    graph = LineageGraph()
    print(json.dumps(graph.to_dict(), indent=2))


def cmd_dashboard(_args):
    """Launch the Streamlit dashboard."""
    try:
        import subprocess
        from pathlib import Path

        app_path = Path(__file__).parent / "dashboard" / "app.py"
        subprocess.run(
            ["streamlit", "run", str(app_path), "--server.headless", "true"],
            check=True,
        )
    except FileNotFoundError:
        print("Streamlit not found. Install with: pip install ouroboros-agent[dashboard]")
        sys.exit(1)


def cmd_export_genome(args):
    """Export current genome as YAML bundle."""
    from ouroboros.engine.genome_bundle import export_genome

    export_genome(args.output)


def cmd_import_genome(args):
    """Import genome from YAML bundle."""
    from ouroboros.engine.genome_bundle import import_genome

    import_genome(args.input)


def cmd_add_problem(args):
    """Add a new benchmark problem."""
    from ouroboros.engine.problem_builder import create_problem, get_next_problem_id

    problem_id = args.id or get_next_problem_id()

    buggy_code = ""
    test_code = ""

    if args.code_file:
        from pathlib import Path

        buggy_code = Path(args.code_file).read_text()
    if args.test_file:
        from pathlib import Path

        test_code = Path(args.test_file).read_text()

    if not buggy_code or not test_code:
        print("Error: --code-file and --test-file are required")
        sys.exit(1)

    create_problem(
        problem_id=problem_id,
        slug=args.slug,
        title=args.title,
        description=args.description or f"Fix bug in {args.module}",
        module=args.module,
        buggy_code=buggy_code,
        test_code=test_code,
    )


def cmd_list_recipes(_args):
    """List available evolution recipes."""
    from ouroboros.engine.recipes import list_recipes

    recipes = list_recipes()
    if not recipes:
        print("No recipes found. Add YAML files to recipes/ directory.")
        return

    print("Available recipes:")
    for name in recipes:
        print(f"  - {name}")


def cmd_init(_args):
    """Initialize a new ouroboros workspace."""
    from pathlib import Path

    dirs = [
        "benchmarks/problems",
        "generations",
        "results",
        "src/ouroboros/agent/prompts",
        "src/ouroboros/agent/tools",
    ]

    for d in dirs:
        Path(d).mkdir(parents=True, exist_ok=True)
        print(f"Created {d}/")

    print("\nWorkspace initialized. Add problems with: ouroboros add-problem")


def main():
    parser = argparse.ArgumentParser(
        prog="ouroboros",
        description="Self-improving coding agent",
    )
    sub = parser.add_subparsers(dest="command")

    # evolve
    p_evolve = sub.add_parser("evolve", help="Run evolution cycles")
    p_evolve.add_argument("--generations", type=int, default=5)
    p_evolve.add_argument("--target", choices=["mini", "swe-bench"], default="mini")
    p_evolve.add_argument("--start-gen", default=None)
    p_evolve.add_argument("--problems", type=int, default=None)
    p_evolve.add_argument("--backend", default="claude-cli")
    p_evolve.add_argument("--model", default=None)
    p_evolve.set_defaults(func=cmd_evolve)

    # evaluate
    p_eval = sub.add_parser("evaluate", help="Run evaluation only")
    p_eval.add_argument("--generation", required=True)
    p_eval.add_argument("--target", choices=["mini", "swe-bench"], default="mini")
    p_eval.add_argument("--problems", type=int, default=None)
    p_eval.add_argument("--backend", default=None)
    p_eval.add_argument("--model", default=None)
    p_eval.set_defaults(func=cmd_evaluate)

    # diff
    p_diff = sub.add_parser("diff", help="Show diff between generations")
    p_diff.add_argument("from_gen", nargs="?", default=None)
    p_diff.add_argument("to_gen", nargs="?", default=None)
    p_diff.set_defaults(func=cmd_diff)

    # lineage
    p_lineage = sub.add_parser("lineage", help="Show full lineage as JSON")
    p_lineage.set_defaults(func=cmd_lineage)

    # dashboard
    p_dash = sub.add_parser("dashboard", help="Launch Streamlit dashboard")
    p_dash.set_defaults(func=cmd_dashboard)

    # export-genome
    p_export = sub.add_parser("export-genome", help="Export genome as YAML bundle")
    p_export.add_argument("--output", default="genome-bundle.yaml")
    p_export.set_defaults(func=cmd_export_genome)

    # import-genome
    p_import = sub.add_parser("import-genome", help="Import genome from YAML bundle")
    p_import.add_argument("--input", required=True)
    p_import.set_defaults(func=cmd_import_genome)

    # add-problem
    p_add = sub.add_parser("add-problem", help="Add a new benchmark problem")
    p_add.add_argument("--id", default=None)
    p_add.add_argument("--slug", required=True)
    p_add.add_argument("--title", required=True)
    p_add.add_argument("--description", default=None)
    p_add.add_argument("--module", required=True)
    p_add.add_argument("--code-file", required=True)
    p_add.add_argument("--test-file", required=True)
    p_add.set_defaults(func=cmd_add_problem)

    # list-recipes
    p_recipes = sub.add_parser("list-recipes", help="List available evolution recipes")
    p_recipes.set_defaults(func=cmd_list_recipes)

    # init
    p_init = sub.add_parser("init", help="Initialize workspace")
    p_init.set_defaults(func=cmd_init)

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(1)

    args.func(args)


if __name__ == "__main__":
    main()
