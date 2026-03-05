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
│ 5. Mutate genome  │───prompt───▶ claude -p "analyze failures
│ 6. Validate       │              and propose genome edits"
│ 7. Select/commit  │
└───────────────────┘
```

## Results

| Generation | Benchmark | Resolve Rate | Avg Duration | Key Mutation |
|------------|-----------|-------------|-------------|-------------|
| gen-000 | 25 problems | **23/25 (92%)** | 33s | Baseline (minimal prompt) |
| gen-001 | 25 problems | **24/25 (96%)** | 33s | Learned recursive descent parser pattern |
| gen-002 | 25 problems | **24/25 (96%)** | 33s | Text-processing patterns |
| gen-003 | 25 problems | **24/25 (96%)** | 32s | Fix checklist refinement |

**Self-improvement demonstrated:** 92% -> 96% through autonomous genome mutation.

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

# Run autonomous evolution (5 generations)
python -m ouroboros.engine.evolve --generations 5 --target mini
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
│   │   ├── analyzer.py  # Failure pattern analysis
│   │   ├── mutator.py   # Genome mutation via claude -p
│   │   └── evolve.py    # Full autonomous evolution CLI
│   ├── agent/           # EVOLVABLE — the genome
│   │   ├── prompts/     # Markdown prompt templates
│   │   ├── tools/       # Python utilities
│   │   └── config.yaml  # Parameters
│   └── targets/         # Benchmark adapters
├── benchmarks/problems/ # 25 hand-crafted bug-fix problems
├── generations/         # Scores + mutation logs per generation
├── tests/               # Engine unit tests (20 passing)
└── docs/                # Methodology and evolution log
```

## Safety

- **AST-based code safety check** — LLM-generated code is scanned for dangerous imports (os, subprocess, socket, etc.) and builtins (eval, exec) before execution
- **Stripped subprocess environment** — scored code runs with minimal PATH, no HOME access
- **Path traversal protection** — mutator validates all file paths resolve inside `agent/` directory
- **Input validation** — generation names, module names validated against strict patterns
- **Mutation limits** — max 5 files, 50KB per file, existing files only (no arbitrary creation)
- **Post-mutation integrity check** — Python syntax and YAML validity verified after every mutation
- The evolution engine is fixed and never modified by the agent
- Every generation is a tagged git commit with full rollback capability
- No API keys needed — uses `claude -p` on Max subscription
- **Planned:** Docker containerization for full sandbox isolation

## Roadmap

| Phase | Weeks | Fitness Function | Status |
|-------|-------|-----------------|--------|
| 1: Mini-benchmark | 1-2 | Custom benchmark resolve rate | **Done** (96%) |
| 2: SWE-bench | 3-8 | SWE-bench Lite resolve rate | Next |
| 3: Real repos | 9-12 | PR acceptance rate | Planned |
