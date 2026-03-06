"""Evolution CLI: runs the full autonomous evolution cycle.

Usage:
    python -m ouroboros.engine.evolve --generations 5 --target mini
"""

import argparse
import json
import py_compile
from datetime import datetime, timezone
from pathlib import Path

import yaml

from ouroboros.engine.analyzer import analyze_failures, format_analysis
from ouroboros.engine.generation import (
    get_current_generation,
    tag_generation,
    validate_generation_name,
)
from ouroboros.engine.harness import run
from ouroboros.engine.mutator import (
    AGENT_DIR,
    apply_mutations,
    backup_genome,
    propose_mutations,
    revert_mutations,
)
from ouroboros.engine.tracker import load_results

REPO_ROOT = Path(__file__).resolve().parents[3]
STATUS_PATH = REPO_ROOT / "STATUS.md"


def verify_genome_integrity() -> list[str]:
    """Verify mutated genome files are syntactically valid.

    Returns list of error messages (empty = all OK).
    Checks: Python syntax, YAML validity, and AST safety for tool files.
    """
    from ouroboros.engine.scorer import _check_code_safety

    errors = []
    for py_file in AGENT_DIR.rglob("*.py"):
        try:
            py_compile.compile(str(py_file), doraise=True)
        except py_compile.PyCompileError as e:
            errors.append(f"Syntax error in {py_file.name}: {e}")

        # AST safety check for tool files (not __init__.py)
        if "tools" in py_file.parts and py_file.name != "__init__.py":
            safety_error = _check_code_safety(py_file.read_text())
            if safety_error:
                errors.append(f"Safety error in {py_file.name}: {safety_error}")

    for yaml_file in AGENT_DIR.rglob("*.yaml"):
        try:
            content = yaml_file.read_text()
            yaml.safe_load(content)
        except yaml.YAMLError as e:
            errors.append(f"YAML error in {yaml_file.name}: {e}")

    return errors


def update_status(phase: str, detail: str) -> None:
    """Update STATUS.md with current progress."""
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    status_line = f"**{phase}** — {detail} (updated {timestamp})"

    if STATUS_PATH.exists():
        content = STATUS_PATH.read_text()
        # Update the "Current State" section
        if "## Current State" in content:
            lines = content.split("\n")
            new_lines = []
            in_state = False
            replaced = False
            for line in lines:
                if line.startswith("## Current State"):
                    in_state = True
                    new_lines.append(line)
                    continue
                if in_state and line.startswith("- **Phase:**"):
                    new_lines.append(f"- **Phase:** {status_line}")
                    replaced = True
                    continue
                if in_state and line.startswith("- **Last Updated:**"):
                    new_lines.append(f"- **Last Updated:** {timestamp}")
                    continue
                new_lines.append(line)
            if replaced:
                STATUS_PATH.write_text("\n".join(new_lines))
                return

    # Fallback: append
    with open(STATUS_PATH, "a") as f:
        f.write(f"\n{status_line}\n")


def get_next_gen_name(current: str | None) -> str:
    """Compute the next generation name."""
    if not current:
        return "gen-001"
    num = int(current.split("-")[1])
    return f"gen-{num + 1:03d}"


def evolve_one_generation(
    current_gen: str,
    next_gen: str,
    target: str,
    problems: list[dict],
    max_problems: int | None = None,
    backend_name: str = "claude-cli",
    model: str | None = None,
) -> dict:
    """Run one evolution cycle: evaluate → analyze → mutate → validate → select."""
    print(f"\n{'=' * 60}")
    print(f"EVOLUTION: {current_gen} → {next_gen}")
    print(f"{'=' * 60}\n")

    # Step 1: Evaluate current generation (if not already evaluated)
    try:
        current_results = load_results(current_gen)
        print(
            f"Loaded existing results for {current_gen}: "
            f"{current_results['summary']['resolved']}/{current_results['summary']['total']} "
            f"({current_results['summary']['resolve_rate'] * 100:.0f}%)"
        )
    except FileNotFoundError:
        print(f"Running evaluation for {current_gen}...")
        update_status("Evaluating", f"Running {current_gen} against {target}")
        run(current_gen, target, max_problems)
        current_results = load_results(current_gen)

    current_rate = current_results["summary"]["resolve_rate"]

    # Step 2: Check if already perfect
    if current_rate == 1.0:
        print(f"\n{current_gen} already achieves 100%. No room for improvement.")
        print("Consider adding harder problems to create differentiation.")
        return {
            "generation": next_gen,
            "status": "skipped",
            "reason": "current generation already at 100%",
            "current_rate": current_rate,
        }

    # Step 3: Analyze failures
    print(f"\nAnalyzing failures for {current_gen}...")
    update_status("Analyzing", f"Failure analysis for {current_gen}")
    analysis = analyze_failures(current_gen)
    print(format_analysis(analysis))

    # Step 4: Propose mutations
    print("\nProposing genome mutations...")
    update_status("Mutating", f"Proposing edits for {next_gen}")

    try:
        mutations = propose_mutations(current_gen, problems, backend_name=backend_name, model=model)
    except RuntimeError as e:
        print(f"Mutation failed: {e}")
        return {
            "generation": next_gen,
            "status": "failed",
            "reason": f"mutation proposal failed: {type(e).__name__}",
            "current_rate": current_rate,
        }

    print(f"Proposed {len(mutations)} file changes:")
    for filepath in mutations:
        print(f"  - {filepath}")

    # Step 5: Backup current genome
    backups = backup_genome()

    # Step 6: Apply mutations
    print("\nApplying mutations...")
    modified = apply_mutations(mutations)
    print(f"Modified: {modified}")

    # Step 6b: Verify integrity of mutated genome
    integrity_errors = verify_genome_integrity()
    if integrity_errors:
        print("\nIntegrity check failed:")
        for err in integrity_errors:
            print(f"  - {err}")
        print("Reverting mutations...")
        revert_mutations(mutations, backups)
        return {
            "generation": next_gen,
            "status": "failed",
            "reason": f"integrity check failed: {integrity_errors[0]}",
            "current_rate": current_rate,
        }

    # Step 7: Validate — run evaluation with mutated genome
    print(f"\nValidating mutated genome ({next_gen})...")
    update_status("Validating", f"Running {next_gen} evaluation")

    try:
        run(next_gen, target, max_problems)
        new_results = load_results(next_gen)
        new_rate = new_results["summary"]["resolve_rate"]
    except Exception as e:
        print(f"Validation failed: {e}")
        print("Reverting mutations...")
        revert_mutations(mutations, backups)
        return {
            "generation": next_gen,
            "status": "failed",
            "reason": f"validation failed: {e}",
            "current_rate": current_rate,
        }

    # Step 8: Select — keep if improved or equal, revert if worse
    print(f"\n{'=' * 40}")
    print(
        f"SELECTION: {current_gen} ({current_rate * 100:.0f}%) vs {next_gen} ({new_rate * 100:.0f}%)"
    )

    if new_rate >= current_rate:
        print(f"KEEPING {next_gen} (improved or maintained)")
        tag_generation(
            next_gen, f"Resolve rate: {new_rate * 100:.0f}% (from {current_rate * 100:.0f}%)"
        )
        update_status("Selected", f"{next_gen}: {new_rate * 100:.0f}% resolve rate")

        # Log the mutation details
        mutation_log = {
            "generation": next_gen,
            "parent": current_gen,
            "mutations": {path: "modified" for path in modified},
            "resolve_rate_before": current_rate,
            "resolve_rate_after": new_rate,
            "delta": round(new_rate - current_rate, 4),
        }
        log_path = REPO_ROOT / "generations" / f"{next_gen}-mutations.json"
        log_path.write_text(json.dumps(mutation_log, indent=2))

        return {
            "generation": next_gen,
            "status": "accepted",
            "current_rate": new_rate,
            "previous_rate": current_rate,
            "delta": round(new_rate - current_rate, 4),
            "mutations": modified,
        }
    else:
        print(f"REVERTING {next_gen} (performance decreased)")
        revert_mutations(mutations, backups)
        update_status(
            "Reverted", f"{next_gen} reverted: {new_rate * 100:.0f}% < {current_rate * 100:.0f}%"
        )
        return {
            "generation": next_gen,
            "status": "rejected",
            "reason": "performance decreased",
            "current_rate": current_rate,
            "attempted_rate": new_rate,
        }


def evolve(
    num_generations: int,
    target: str,
    start_gen: str | None = None,
    max_problems: int | None = None,
    backend_name: str = "claude-cli",
    model: str | None = None,
) -> list[dict]:
    """Run multiple evolution cycles."""
    if target == "mini":
        from ouroboros.targets.mini_bench import load_problems
    else:
        from ouroboros.targets.swe_bench import load_problems

    problems = load_problems()
    if max_problems:
        eval_problems = problems[:max_problems]
    else:
        eval_problems = problems

    current_gen = start_gen or get_current_generation() or "gen-000"
    validate_generation_name(current_gen)
    print(f"Starting evolution from {current_gen}")
    print(f"Target: {target} | Problems: {len(eval_problems)} | Generations: {num_generations}")

    history = []
    for _i in range(num_generations):
        next_gen = get_next_gen_name(current_gen)

        result = evolve_one_generation(
            current_gen,
            next_gen,
            target,
            eval_problems,
            max_problems,
            backend_name=backend_name,
            model=model,
        )
        history.append(result)

        if result["status"] == "accepted":
            current_gen = next_gen
        elif result["status"] == "skipped":
            print("\nEvolution halted: no room for improvement.")
            break

        print()

    # Final summary
    print(f"\n{'=' * 60}")
    print("EVOLUTION SUMMARY")
    print(f"{'=' * 60}")
    for entry in history:
        gen = entry["generation"]
        status = entry["status"]
        if status == "accepted":
            print(
                f"  {gen}: ACCEPTED ({entry['previous_rate'] * 100:.0f}% → {entry['current_rate'] * 100:.0f}%)"
            )
        elif status == "rejected":
            print(
                f"  {gen}: REJECTED (attempted {entry['attempted_rate'] * 100:.0f}%, kept {entry['current_rate'] * 100:.0f}%)"
            )
        elif status == "skipped":
            print(f"  {gen}: SKIPPED ({entry.get('reason', '')})")
        else:
            print(f"  {gen}: FAILED ({entry.get('reason', '')})")

    # Save evolution history
    history_path = REPO_ROOT / "results" / "evolution-history.json"
    history_path.parent.mkdir(parents=True, exist_ok=True)
    history_path.write_text(json.dumps(history, indent=2, default=str))
    print(f"\nHistory saved to {history_path}")

    return history


def main():
    parser = argparse.ArgumentParser(description="Run autonomous evolution cycles")
    parser.add_argument(
        "--generations", type=int, default=5, help="Number of generations to evolve"
    )
    parser.add_argument("--target", choices=["mini", "swe-bench"], default="mini")
    parser.add_argument("--start-gen", default=None, help="Starting generation (default: latest)")
    parser.add_argument("--problems", type=int, default=None, help="Max problems per evaluation")
    parser.add_argument(
        "--backend", default="claude-cli", help="LLM backend (claude-cli, openai, anthropic)"
    )
    parser.add_argument("--model", default=None, help="Model name override")
    args = parser.parse_args()

    evolve(
        args.generations,
        args.target,
        args.start_gen,
        args.problems,
        backend_name=args.backend,
        model=args.model,
    )


if __name__ == "__main__":
    main()
