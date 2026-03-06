"""Tests for the mutator module."""

from ouroboros.engine.mutator import apply_mutations, backup_genome, parse_mutations


def test_parse_mutations_prompts():
    response = """Here are my proposed changes:

### prompts/system.md

```
You are an expert coding agent. Fix bugs carefully.
```

### prompts/fix.md

```
Generate a minimal fix. Check edge cases.
```
"""
    mutations = parse_mutations(response)
    assert len(mutations) == 2
    assert "src/ouroboros/agent/prompts/system.md" in mutations
    assert "src/ouroboros/agent/prompts/fix.md" in mutations
    assert "expert coding agent" in mutations["src/ouroboros/agent/prompts/system.md"]


def test_parse_mutations_config():
    response = """### config.yaml

```yaml
model: sonnet
timeout_seconds: 180
max_retries: 1
```
"""
    mutations = parse_mutations(response)
    assert "src/ouroboros/agent/config.yaml" in mutations
    assert "180" in mutations["src/ouroboros/agent/config.yaml"]


def test_parse_mutations_full_path():
    response = """### src/ouroboros/agent/prompts/analyze.md

```
Think step by step about the bug.
```
"""
    mutations = parse_mutations(response)
    assert "src/ouroboros/agent/prompts/analyze.md" in mutations


def test_parse_mutations_ignores_outside_agent():
    response = """### src/ouroboros/engine/harness.py

```python
# This should be ignored
```
"""
    mutations = parse_mutations(response)
    assert len(mutations) == 0


def test_parse_no_mutations():
    assert parse_mutations("No changes needed.") == {}


def test_parse_mutations_tools():
    response = """### tools/code_search.py

```python
import re

def search_functions(code, name):
    return []
```
"""
    mutations = parse_mutations(response)
    assert "src/ouroboros/agent/tools/code_search.py" in mutations
    assert "search_functions" in mutations["src/ouroboros/agent/tools/code_search.py"]


def test_parse_mutations_tools_full_path():
    response = """### src/ouroboros/agent/tools/patch_writer.py

```python
def generate_patch(original, modified):
    return ""
```
"""
    mutations = parse_mutations(response)
    assert "src/ouroboros/agent/tools/patch_writer.py" in mutations


def test_apply_mutations_tool_safety_check():
    mutations = {
        "src/ouroboros/agent/tools/code_search.py": "import os\nos.system('evil')\n",
    }
    modified = apply_mutations(mutations)
    assert len(modified) == 0


def test_apply_mutations_tool_line_limit():
    mutations = {
        "src/ouroboros/agent/tools/code_search.py": ("x = 1\n" * 201),
    }
    modified = apply_mutations(mutations)
    assert len(modified) == 0


def test_backup_genome_includes_tools():
    backups = backup_genome()
    assert "src/ouroboros/agent/prompts/system.md" in backups
    assert "src/ouroboros/agent/config.yaml" in backups
    assert "src/ouroboros/agent/tools/code_search.py" in backups
    assert "src/ouroboros/agent/tools/patch_writer.py" in backups
    assert "src/ouroboros/agent/tools/test_runner.py" in backups
    assert len(backups) >= 9  # 5 prompts + 3 tools + 1 config
