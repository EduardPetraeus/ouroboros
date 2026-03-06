"""Mutator: proposes genome edits based on failure analysis.

Uses claude -p to analyze failures and suggest specific changes to
the agent's prompts, tools, and config.
"""

import os
import re
from pathlib import Path


from ouroboros.engine.analyzer import analyze_failures, format_analysis

REPO_ROOT = Path(__file__).resolve().parents[3]
AGENT_DIR = REPO_ROOT / "src" / "ouroboros" / "agent"

MAX_MUTATION_SIZE_BYTES = 50_000  # 50KB per file
MAX_MUTATIONS_PER_GENERATION = 5
MAX_TOOL_LINES = 200

MUTATION_SYSTEM_PROMPT = """\
You are a genome engineer for a self-improving coding agent.

You will receive:
1. The agent's current genome (prompt templates, tool source code, and config)
2. A failure analysis showing which problems the agent failed on and why
3. The failed problems with their descriptions

Your task: propose SPECIFIC edits to the genome files to improve the agent's
performance on the failed problems WITHOUT breaking what already works.

Rules:
- Output each file change as a section with the file path as heading
- Include the COMPLETE file content (not just the diff)
- You may modify prompt files in src/ouroboros/agent/prompts/
- You may modify tool files in src/ouroboros/agent/tools/ (Python code)
- Do NOT modify config.yaml (model and timeout are fixed constraints)
- Do NOT modify src/ouroboros/agent/tools/__init__.py
- Tool file rules: max 200 lines, only safe imports (re, math, collections, etc.),
  preserve existing function signatures (name + parameters)
- Keep changes minimal and targeted — max 3 files per mutation
- Focus on the most impactful change first

Output format (follow exactly):

### path/to/file.md

```
complete file content here
```

### path/to/another.yaml

```yaml
complete file content here
```
"""


def build_mutation_prompt(generation: str, problems: list[dict]) -> str:
    """Build the mutation prompt from failure analysis and current genome."""
    analysis = analyze_failures(generation)

    # Load current genome files (prompts + tools + config)
    genome_contents = {}
    for md_file in sorted((AGENT_DIR / "prompts").glob("*.md")):
        genome_contents[f"prompts/{md_file.name}"] = md_file.read_text()
    for py_file in sorted((AGENT_DIR / "tools").glob("*.py")):
        if py_file.name == "__init__.py":
            continue
        genome_contents[f"tools/{py_file.name}"] = py_file.read_text()
    config_path = AGENT_DIR / "config.yaml"
    genome_contents["config.yaml"] = config_path.read_text()

    # Collect failed problem details
    failed_problems = []
    for p in problems:
        if p["id"] in analysis["failure_ids"]:
            failed_problems.append(p)

    parts = [
        "## Current Genome\n",
    ]
    for path, content in genome_contents.items():
        parts.append(f"### {path}\n```\n{content}\n```\n")

    parts.append(f"\n## Failure Analysis\n\n{format_analysis(analysis)}\n")

    if failed_problems:
        parts.append("\n## Failed Problems\n")
        for p in failed_problems:
            parts.append(f"\n### Problem {p['id']}: {p['title']}\n")
            parts.append(f"**Description:** {p['description']}\n")
            parts.append(f"**Code ({p['module']}.py):**\n```python\n{p['code']}\n```\n")

    return "\n".join(parts)


def parse_mutations(response: str) -> dict[str, str]:
    """Parse mutation response into {filepath: content} dict."""
    mutations = {}

    # Match ### path/to/file followed by a code block
    pattern = r"###\s+([\w./\-]+)\s*\n+```[\w]*\s*\n(.*?)```"
    matches = re.findall(pattern, response, re.DOTALL)

    for filepath, content in matches:
        # Normalize path
        filepath = filepath.strip()
        if not filepath.startswith("src/ouroboros/agent/"):
            # Try to prepend if it looks like a relative agent path
            if (
                filepath.startswith("prompts/")
                or filepath.startswith("tools/")
                or filepath == "config.yaml"
            ):
                filepath = f"src/ouroboros/agent/{filepath}"
            else:
                continue  # Skip files outside agent directory

        mutations[filepath] = content.strip() + "\n"

    return mutations


def apply_mutations(mutations: dict[str, str]) -> list[str]:
    """Apply mutations to genome files. Returns list of modified file paths.

    Security: validates paths resolve inside agent/ and enforces size limits.
    For .py files, also runs AST safety check and enforces line limit.
    """
    if len(mutations) > MAX_MUTATIONS_PER_GENERATION:
        print(
            f"BLOCKED: {len(mutations)} mutations exceeds limit of {MAX_MUTATIONS_PER_GENERATION}"
        )
        mutations = dict(list(mutations.items())[:MAX_MUTATIONS_PER_GENERATION])

    allowed_dir = (REPO_ROOT / "src" / "ouroboros" / "agent").resolve()
    modified = []

    for filepath, content in mutations.items():
        # Resolve to catch path traversal via ../
        full_path = (REPO_ROOT / filepath).resolve()

        if not str(full_path).startswith(str(allowed_dir) + os.sep):
            print(f"BLOCKED: {filepath} resolves outside agent/ directory")
            continue

        # Only allow modifying existing files (no arbitrary file creation)
        if not full_path.exists():
            print(f"BLOCKED: {filepath} does not exist (no new file creation)")
            continue

        # Enforce size limit
        if len(content.encode("utf-8")) > MAX_MUTATION_SIZE_BYTES:
            print(f"BLOCKED: {filepath} content exceeds {MAX_MUTATION_SIZE_BYTES} byte limit")
            continue

        # Extra checks for Python tool files
        if filepath.endswith(".py"):
            # Line limit
            line_count = content.count("\n") + 1
            if line_count > MAX_TOOL_LINES:
                print(f"BLOCKED: {filepath} has {line_count} lines (max {MAX_TOOL_LINES})")
                continue

            # AST safety check (reuse scorer's check)
            from ouroboros.engine.scorer import _check_code_safety

            safety_error = _check_code_safety(content)
            if safety_error:
                print(f"BLOCKED: {filepath} failed safety check: {safety_error}")
                continue

        full_path.write_text(content)
        modified.append(filepath)

    return modified


def revert_mutations(mutations: dict[str, str], backups: dict[str, str]) -> None:
    """Revert mutations using backup contents."""
    for filepath, original_content in backups.items():
        full_path = REPO_ROOT / filepath
        full_path.write_text(original_content)


def backup_genome() -> dict[str, str]:
    """Create a backup of all current genome files (prompts + tools + config)."""
    backups = {}
    for md_file in sorted((AGENT_DIR / "prompts").glob("*.md")):
        rel_path = f"src/ouroboros/agent/prompts/{md_file.name}"
        backups[rel_path] = md_file.read_text()

    for py_file in sorted((AGENT_DIR / "tools").glob("*.py")):
        if py_file.name == "__init__.py":
            continue
        rel_path = f"src/ouroboros/agent/tools/{py_file.name}"
        backups[rel_path] = py_file.read_text()

    config_path = AGENT_DIR / "config.yaml"
    backups["src/ouroboros/agent/config.yaml"] = config_path.read_text()
    return backups


def propose_mutations(
    generation: str,
    problems: list[dict],
    backend_name: str = "claude-cli",
    model: str | None = None,
) -> dict[str, str]:
    """Use an LLM backend to propose genome mutations based on failures."""
    from ouroboros.engine.backends import get_backend

    mutation_prompt = build_mutation_prompt(generation, problems)

    backend = get_backend(backend_name, model=model or "sonnet", timeout=300)
    response = backend.generate(MUTATION_SYSTEM_PROMPT, mutation_prompt)

    mutations = parse_mutations(response)
    if not mutations:
        raise RuntimeError("No valid mutations parsed from LLM response")

    return mutations
