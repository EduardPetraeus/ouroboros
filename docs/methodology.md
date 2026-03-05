# Methodology

## Core Concept

Ouroboros is a self-improving coding agent. The model (Claude) stays fixed —
only the agent's code, prompts, and strategies evolve across generations.

## How It Works

1. **Genome**: The agent's behavior is defined by a set of prompt templates,
   Python tools, and configuration parameters in `src/ouroboros/agent/`.

2. **Evaluation**: Each generation is scored against a benchmark of bug-fix
   problems. The agent receives an issue description and buggy code, and must
   produce a correct fix.

3. **Evolution**: After evaluation, failure patterns are analyzed. A mutation
   step proposes changes to the genome (prompts, tools, config). Changes are
   validated on held-out problems before being committed.

4. **Selection**: If the mutated genome outperforms the previous generation,
   it becomes the new baseline. Otherwise, it is discarded.

## Metrics

- **Resolve rate**: Fraction of problems where the agent's fix passes all tests
- **Duration**: Average time per problem
- **Mutation attribution**: Which genome change caused which improvement

## Benchmarks

- **Mini-benchmark**: 5 hand-crafted Python bug-fix problems (no Docker required)
- **SWE-bench Lite**: 300 real-world Python bugs from open source projects (Docker required)

## Safety

- All untrusted code runs in Docker containers (isolated Linux VM)
- The evolution engine is fixed and never modified by the agent
- Every generation is a tagged git commit with full rollback capability
