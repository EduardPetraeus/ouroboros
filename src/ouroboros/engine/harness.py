"""Harness: orchestrates running the agent genome against benchmark problems."""

import argparse
import sys
import time
from pathlib import Path

import yaml

from ouroboros.engine.backends import get_backend
from ouroboros.engine.scorer import score_patch
from ouroboros.engine.tracker import save_results

REPO_ROOT = Path(__file__).resolve().parents[3]
AGENT_DIR = REPO_ROOT / "src" / "ouroboros" / "agent"


def load_genome() -> dict:
    """Load the current genome (prompts + config)."""
    prompts = {}
    prompts_dir = AGENT_DIR / "prompts"
    for md_file in sorted(prompts_dir.glob("*.md")):
        prompts[md_file.stem] = md_file.read_text()

    config_path = AGENT_DIR / "config.yaml"
    config = yaml.safe_load(config_path.read_text())

    return {"prompts": prompts, "config": config}


def build_prompt(genome: dict, problem: dict) -> tuple[str, str]:
    """Build system prompt and user message from genome + problem."""
    system_prompt = genome["prompts"]["system"]

    user_parts = [
        f"## Issue\n\n{problem['description']}",
        f"\n## Buggy Code (`{problem['module']}.py`)\n\n```python\n{problem['code']}\n```",
    ]

    # Include extra modules for multi-file problems
    for extra_name, extra_code in problem.get("extra_modules", {}).items():
        user_parts.append(
            f"\n## Supporting Module (`{extra_name}.py`)\n\n```python\n{extra_code}\n```"
        )

    user_parts.append(
        f"\n## Test File (`test_{problem['module']}.py`)\n\n```python\n{problem['test_code']}\n```"
    )

    for phase in ["analyze", "diagnose", "fix"]:
        if phase in genome["prompts"]:
            user_parts.append(f"\n## {phase.title()} Instructions\n\n{genome['prompts'][phase]}")

    user_message = "\n".join(user_parts)
    return system_prompt, user_message


def call_agent(system_prompt: str, user_message: str, config: dict) -> str:
    """Call the configured backend with the constructed prompt."""
    backend_name = config.get("backend", "claude-cli")
    model = config.get("model")
    timeout = config.get("timeout_seconds", 300)

    backend = get_backend(backend_name, model=model, timeout=timeout)
    return backend.generate(system_prompt, user_message)


def run(
    generation: str,
    target: str,
    max_problems: int | None = None,
    backend_name: str | None = None,
    model: str | None = None,
) -> list[dict]:
    """Run a full evaluation of the current genome against a benchmark target."""
    genome = load_genome()

    # CLI overrides for backend/model
    if backend_name:
        genome["config"]["backend"] = backend_name
    if model:
        genome["config"]["model"] = model

    if target == "mini":
        from ouroboros.targets.mini_bench import load_problems
    else:
        from ouroboros.targets.swe_bench import load_problems

    problems = load_problems()
    if max_problems:
        problems = problems[:max_problems]

    print(f"=== Ouroboros Evaluation: {generation} ===")
    print(f"Target: {target} | Problems: {len(problems)}")
    print(f"Backend: {genome['config'].get('backend', 'claude-cli')}")
    print(f"Model: {genome['config'].get('model', 'default')}")
    print()

    results = []
    for i, problem in enumerate(problems, 1):
        print(f"[{i}/{len(problems)}] {problem['id']}: {problem['title']}...", end=" ", flush=True)

        system_prompt, user_message = build_prompt(genome, problem)

        start_time = time.time()
        try:
            agent_output = call_agent(system_prompt, user_message, genome["config"])
        except Exception as e:
            duration = time.time() - start_time
            print(f"ERROR ({duration:.1f}s)")
            results.append(
                {
                    "problem_id": problem["id"],
                    "resolved": False,
                    "error": str(e),
                    "duration_seconds": duration,
                }
            )
            continue

        duration = time.time() - start_time

        score = score_patch(problem, agent_output)

        results.append(
            {
                "problem_id": problem["id"],
                "resolved": score["resolved"],
                "error": score.get("error"),
                "duration_seconds": duration,
                "agent_output_length": len(agent_output),
            }
        )

        status = "PASS" if score["resolved"] else "FAIL"
        print(f"{status} ({duration:.1f}s)")

    resolved = sum(1 for r in results if r["resolved"])
    total = len(results)
    rate = (resolved / total * 100) if total > 0 else 0
    print(f"\n=== Results: {resolved}/{total} resolved ({rate:.0f}%) ===")

    save_results(generation, results, genome)
    return results


def main():
    parser = argparse.ArgumentParser(description="Run ouroboros agent evaluation")
    parser.add_argument("--generation", required=True, help="Generation name (e.g. gen-000)")
    parser.add_argument("--target", choices=["mini", "swe-bench"], default="mini")
    parser.add_argument("--problems", type=int, default=None, help="Max problems to run")
    parser.add_argument(
        "--backend", default=None, help="LLM backend (claude-cli, openai, anthropic)"
    )
    parser.add_argument("--model", default=None, help="Model name override")
    args = parser.parse_args()

    from ouroboros.engine.generation import validate_generation_name

    validate_generation_name(args.generation)

    results = run(args.generation, args.target, args.problems, args.backend, args.model)

    resolved = sum(1 for r in results if r["resolved"])
    sys.exit(0 if resolved > 0 else 1)


if __name__ == "__main__":
    main()
