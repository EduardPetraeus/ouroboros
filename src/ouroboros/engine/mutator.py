"""Mutator: proposes genome edits based on failure analysis.

Uses claude -p to analyze failures and suggest specific changes to
the agent's prompts, tools, and config.
"""

import os
import re
import shutil
import subprocess
from pathlib import Path


from ouroboros.engine.analyzer import analyze_failures, format_analysis

REPO_ROOT = Path(__file__).resolve().parents[3]
AGENT_DIR = REPO_ROOT / "src" / "ouroboros" / "agent"
CLAUDE_BIN = shutil.which("claude") or "/opt/homebrew/bin/claude"

MAX_MUTATION_SIZE_BYTES = 50_000  # 50KB per file
MAX_MUTATIONS_PER_GENERATION = 5

MUTATION_SYSTEM_PROMPT = """\
You are a genome engineer for a self-improving coding agent.

You will receive:
1. The agent's current genome (prompt templates and config)
2. A failure analysis showing which problems the agent failed on and why
3. The failed problems with their descriptions

Your task: propose SPECIFIC edits to the genome files to improve the agent's
performance on the failed problems WITHOUT breaking what already works.

Rules:
- Output each file change as a section with the file path as heading
- Include the COMPLETE file content (not just the diff)
- Only modify prompt files in src/ouroboros/agent/prompts/
- Do NOT modify config.yaml (model and timeout are fixed constraints)
- Do NOT modify tool Python files (prompt changes only)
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

    # Load current genome files
    genome_contents = {}
    for md_file in sorted((AGENT_DIR / "prompts").glob("*.md")):
        genome_contents[f"prompts/{md_file.name}"] = md_file.read_text()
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
            if filepath.startswith("prompts/") or filepath == "config.yaml":
                filepath = f"src/ouroboros/agent/{filepath}"
            else:
                continue  # Skip files outside agent directory

        mutations[filepath] = content.strip() + "\n"

    return mutations


def apply_mutations(mutations: dict[str, str]) -> list[str]:
    """Apply mutations to genome files. Returns list of modified file paths.

    Security: validates paths resolve inside agent/ and enforces size limits.
    """
    if len(mutations) > MAX_MUTATIONS_PER_GENERATION:
        print(f"BLOCKED: {len(mutations)} mutations exceeds limit of {MAX_MUTATIONS_PER_GENERATION}")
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

        full_path.write_text(content)
        modified.append(filepath)

    return modified


def revert_mutations(mutations: dict[str, str], backups: dict[str, str]) -> None:
    """Revert mutations using backup contents."""
    for filepath, original_content in backups.items():
        full_path = REPO_ROOT / filepath
        full_path.write_text(original_content)


def backup_genome() -> dict[str, str]:
    """Create a backup of all current genome files."""
    backups = {}
    for md_file in sorted((AGENT_DIR / "prompts").glob("*.md")):
        rel_path = f"src/ouroboros/agent/prompts/{md_file.name}"
        backups[rel_path] = md_file.read_text()

    config_path = AGENT_DIR / "config.yaml"
    backups["src/ouroboros/agent/config.yaml"] = config_path.read_text()
    return backups


def propose_mutations(generation: str, problems: list[dict]) -> dict[str, str]:
    """Use claude -p to propose genome mutations based on failures."""
    mutation_prompt = build_mutation_prompt(generation, problems)

    cmd = [
        CLAUDE_BIN,
        "-p",
        "--output-format", "text",
        "--system-prompt", MUTATION_SYSTEM_PROMPT,
        "--model", "sonnet",
    ]

    env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}

    result = subprocess.run(
        cmd,
        input=mutation_prompt,
        capture_output=True,
        text=True,
        timeout=300,
        env=env,
    )

    if result.returncode != 0:
        raise RuntimeError(f"Mutation claude -p failed: {result.stderr[:500]}")

    mutations = parse_mutations(result.stdout)
    if not mutations:
        raise RuntimeError("No valid mutations parsed from claude -p response")

    return mutations
