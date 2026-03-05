# Ouroboros

A self-improving coding agent that evolves its own tools, prompts, and strategies across generations — measured against SWE-bench and real open source repos.

## How It Works

The agent's behavior is defined by a **genome** — a set of prompt templates, Python tools, and configuration parameters. The genome is evaluated against benchmark problems, scored, and then mutated based on failure analysis. Mutations that improve performance are kept; others are discarded.

The model (Claude) stays fixed. Only the agent's code evolves.

```
Python Harness                    claude -p (Max subscription)
┌───────────────────┐             ┌──────────────────────────┐
│ 1. Load problem   │             │                          │
│ 2. Inject genome  │───prompt───▶│ Solve problem using      │
│    (prompts +     │             │ genome instructions      │
│     tools)        │◀──patch─────│                          │
│ 3. Score result   │             └──────────────────────────┘
│ 4. Analyze        │
│ 5. Mutate genome  │
│ 6. Select/commit  │
└───────────────────┘
```

## Results

| Generation | Benchmark | Resolve Rate | Avg Duration | Date |
|------------|-----------|-------------|-------------|------|
| gen-000 | mini (5 problems) | **5/5 (100%)** | 8.6s | 2026-03-05 |

## Quick Start

```bash
# Clone and install
git clone https://github.com/EduardPetraeus/ouroboros.git
cd ouroboros
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

# Run tests
python -m pytest tests/ -v

# Run evaluation
python -m ouroboros.engine.harness --generation gen-000 --target mini
```

## Project Structure

```
ouroboros/
├── src/ouroboros/
│   ├── engine/          # FIXED — evaluation infrastructure
│   │   ├── harness.py   # Run agent against problem batch
│   │   ├── scorer.py    # Score patches (apply + test)
│   │   ├── tracker.py   # Track scores across generations
│   │   ├── generation.py # Git tag management
│   │   └── analyzer.py  # Failure pattern analysis
│   ├── agent/           # EVOLVABLE — the genome
│   │   ├── prompts/     # Markdown prompt templates
│   │   ├── tools/       # Python utilities
│   │   └── config.yaml  # Parameters
│   └── targets/         # Benchmark adapters
├── benchmarks/problems/ # Hand-crafted bug-fix problems
├── generations/         # Scores per generation (YAML + JSON)
├── tests/               # Engine unit tests (14 passing)
└── docs/                # Methodology and evolution log
```

## Safety

- All untrusted code runs in Docker containers (isolated Linux VM)
- The evolution engine is fixed and never modified by the agent
- Every generation is a tagged git commit with full rollback capability
- No API keys needed — uses `claude -p` on Max subscription

## Roadmap

| Phase | Weeks | Fitness Function | Status |
|-------|-------|-----------------|--------|
| 1: SWE-bench | 1-6 | SWE-bench Lite resolve rate | Next |
| 2: Seed repos | 7-9 | Fix rate on planted bugs | Planned |
| 3: Real repos | 10-12 | PR acceptance rate | Planned |
