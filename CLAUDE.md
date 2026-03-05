# Ouroboros — Claude Code Instructions

## What This Is

A self-improving coding agent. The `engine/` directory is FIXED infrastructure.
The `agent/` directory is the GENOME that evolves across generations.

## Rules

- Never modify files in `src/ouroboros/engine/` during evolution cycles
- All evolution targets `src/ouroboros/agent/` only
- Every generation must be tagged (gen-000, gen-001, ...)
- All code in English, docstrings in English
- Python 3.12, snake_case, ruff-formatted

## Running

- `python -m ouroboros.engine.harness --generation gen-000 --target mini` — run evaluation
- `python -m pytest tests/` — run engine tests

## Architecture

- `engine/harness.py` — orchestrates agent runs against benchmarks
- `engine/scorer.py` — applies patches and runs tests to score
- `engine/tracker.py` — persists results as JSON in generations/
- `engine/generation.py` — git tag management
- `engine/analyzer.py` — failure pattern analysis
- `agent/` — the genome (prompts, tools, config) that evolves
- `targets/` — benchmark adapters (mini_bench, swe_bench)
- `benchmarks/problems/` — hand-crafted test problems
