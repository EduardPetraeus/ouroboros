"""Tests for the mutator module."""

from ouroboros.engine.mutator import parse_mutations, backup_genome


def test_parse_mutations_prompts():
    response = '''Here are my proposed changes:

### prompts/system.md

```
You are an expert coding agent. Fix bugs carefully.
```

### prompts/fix.md

```
Generate a minimal fix. Check edge cases.
```
'''
    mutations = parse_mutations(response)
    assert len(mutations) == 2
    assert "src/ouroboros/agent/prompts/system.md" in mutations
    assert "src/ouroboros/agent/prompts/fix.md" in mutations
    assert "expert coding agent" in mutations["src/ouroboros/agent/prompts/system.md"]


def test_parse_mutations_config():
    response = '''### config.yaml

```yaml
model: sonnet
timeout_seconds: 180
max_retries: 1
```
'''
    mutations = parse_mutations(response)
    assert "src/ouroboros/agent/config.yaml" in mutations
    assert "180" in mutations["src/ouroboros/agent/config.yaml"]


def test_parse_mutations_full_path():
    response = '''### src/ouroboros/agent/prompts/analyze.md

```
Think step by step about the bug.
```
'''
    mutations = parse_mutations(response)
    assert "src/ouroboros/agent/prompts/analyze.md" in mutations


def test_parse_mutations_ignores_outside_agent():
    response = '''### src/ouroboros/engine/harness.py

```python
# This should be ignored
```
'''
    mutations = parse_mutations(response)
    assert len(mutations) == 0


def test_parse_no_mutations():
    assert parse_mutations("No changes needed.") == {}


def test_backup_genome():
    backups = backup_genome()
    assert "src/ouroboros/agent/prompts/system.md" in backups
    assert "src/ouroboros/agent/config.yaml" in backups
    assert len(backups) >= 6  # 5 prompts + 1 config
