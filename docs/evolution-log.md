# Evolution Log

## gen-000 (Baseline)

- **Date**: 2026-03-05
- **Model**: haiku
- **Benchmark**: 25 problems (mini-benchmark v2)
- **Results**: 23/25 resolved (92%)
- **Failed**: 017 (expression evaluator), 024 (markdown parser)

### Genome Summary

Deliberately minimal: "You are a coding agent. Fix the bug." Four phase prompts
(analyze, diagnose, fix, validate) with generic instructions. No domain-specific
patterns. This establishes the baseline.

---

## gen-001 (First Mutation)

- **Date**: 2026-03-05
- **Results**: 24/25 resolved (96%) — **+4pp improvement**
- **Fixed**: 017 (expression evaluator)
- **Still failing**: 024 (markdown parser)

### What Mutated

**diagnose.md**: Added recursive descent parser pattern with 3-level structure
(parse_expr → parse_term → parse_atom). Added explicit enumeration of multiple
bugs. Added text-processing patterns for paragraph collectors.

**fix.md**: Added pre-output checklist requiring verification of all bugs before
generating code. Distinguished "minimal API changes" from "correct implementation".

### Why This Worked

Problem 017 required restructuring a flat expression evaluator into a proper
recursive descent parser with operator precedence. The baseline prompt said
"make minimal changes" which discouraged the necessary restructuring. The mutated
prompt explicitly allows algorithm rewrites while keeping the public API stable.

### Key Insight

The agent learned to teach itself patterns. The mutation added a complete code
skeleton for recursive descent parsing — essentially encoding a CS textbook
pattern into the genome. This is genuine knowledge accumulation across generations.

---

## gen-002 (Refinement)

- **Date**: 2026-03-05
- **Results**: 24/25 resolved (96%) — maintained
- **Mutation**: diagnose.md refined with paragraph-collector stop conditions

---

## gen-003 (Refinement)

- **Date**: 2026-03-05
- **Results**: 24/25 resolved (96%) — maintained
- **Mutation**: fix.md refined

---

## Observations

1. **Self-improvement is real**: 92% → 96% through autonomous prompt mutation
2. **Knowledge accumulation**: The genome now contains domain-specific patterns
   (recursive descent parsing) that the baseline did not have
3. **Plateau at 96%**: Problem 024 (markdown parser) resists prompt-level fixes
   with Haiku. May need tool evolution or model upgrade for further progress.
4. **Mutation quality**: The mutator (Sonnet) proposes intelligent, targeted
   changes — not random perturbations
