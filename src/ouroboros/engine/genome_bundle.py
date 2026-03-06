"""Genome bundle: export/import genomes as YAML bundles."""

from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[3]
AGENT_DIR = REPO_ROOT / "src" / "ouroboros" / "agent"


def export_genome(output_path: str) -> None:
    """Export the current genome as a single YAML bundle."""
    bundle = {"prompts": {}, "tools": {}, "config": {}}

    for md_file in sorted((AGENT_DIR / "prompts").glob("*.md")):
        bundle["prompts"][md_file.stem] = md_file.read_text()

    for py_file in sorted((AGENT_DIR / "tools").glob("*.py")):
        if py_file.name == "__init__.py":
            continue
        bundle["tools"][py_file.stem] = py_file.read_text()

    config_path = AGENT_DIR / "config.yaml"
    bundle["config"] = yaml.safe_load(config_path.read_text())

    Path(output_path).write_text(
        yaml.dump(bundle, default_flow_style=False, sort_keys=False, allow_unicode=True)
    )
    print(f"Genome exported to {output_path}")


def import_genome(input_path: str) -> list[str]:
    """Import a genome from a YAML bundle. Returns list of modified files."""
    bundle = yaml.safe_load(Path(input_path).read_text())
    modified = []

    for name, content in bundle.get("prompts", {}).items():
        path = AGENT_DIR / "prompts" / f"{name}.md"
        if path.exists():
            path.write_text(content)
            modified.append(str(path.relative_to(REPO_ROOT)))

    for name, content in bundle.get("tools", {}).items():
        path = AGENT_DIR / "tools" / f"{name}.py"
        if path.exists():
            path.write_text(content)
            modified.append(str(path.relative_to(REPO_ROOT)))

    config = bundle.get("config")
    if config:
        config_path = AGENT_DIR / "config.yaml"
        config_path.write_text(yaml.dump(config, default_flow_style=False, sort_keys=False))
        modified.append(str(config_path.relative_to(REPO_ROOT)))

    print(f"Genome imported from {input_path}: {len(modified)} files modified")
    return modified
