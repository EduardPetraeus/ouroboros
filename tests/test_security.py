"""Security tests for ouroboros — validates all hardening measures."""

import pytest

from ouroboros.engine.generation import validate_generation_name
from ouroboros.engine.mutator import apply_mutations, parse_mutations
from ouroboros.engine.scorer import _check_code_safety, _validate_module_name


# --- Generation name validation (Findings 5, 9) ---


def test_valid_generation_names():
    validate_generation_name("gen-000")
    validate_generation_name("gen-001")
    validate_generation_name("gen-9999")


def test_invalid_generation_names():
    with pytest.raises(ValueError):
        validate_generation_name("gen-test")
    with pytest.raises(ValueError):
        validate_generation_name("../../../etc/passwd")
    with pytest.raises(ValueError):
        validate_generation_name("-a")
    with pytest.raises(ValueError):
        validate_generation_name("gen-")
    with pytest.raises(ValueError):
        validate_generation_name("")


# --- Module name validation (Findings 6, 7) ---


def test_valid_module_names():
    _validate_module_name("example")
    _validate_module_name("my_module")
    _validate_module_name("_private")


def test_invalid_module_names():
    with pytest.raises(ValueError):
        _validate_module_name("../../etc/passwd")
    with pytest.raises(ValueError):
        _validate_module_name("path/to/file")
    with pytest.raises(ValueError):
        _validate_module_name("9starts_with_digit")
    with pytest.raises(ValueError):
        _validate_module_name("")


# --- Code safety check (Finding 1) ---


def test_code_safety_allows_normal_code():
    code = "def add(a, b):\n    return a + b\n"
    assert _check_code_safety(code) is None


def test_code_safety_blocks_os_import():
    code = "import os\nos.system('rm -rf /')\n"
    result = _check_code_safety(code)
    assert result is not None
    assert "os" in result


def test_code_safety_blocks_subprocess():
    code = "import subprocess\nsubprocess.run(['ls'])\n"
    result = _check_code_safety(code)
    assert result is not None
    assert "subprocess" in result


def test_code_safety_blocks_from_import():
    code = "from os import system\nsystem('whoami')\n"
    result = _check_code_safety(code)
    assert result is not None


def test_code_safety_blocks_eval():
    code = 'x = eval(\'__import__("os").system("id")\')\n'
    result = _check_code_safety(code)
    assert result is not None
    assert "eval" in result


def test_code_safety_blocks_exec():
    code = "exec('import os')\n"
    result = _check_code_safety(code)
    assert result is not None
    assert "exec" in result


def test_code_safety_allows_safe_imports():
    code = "import re\nimport math\nfrom collections import defaultdict\n"
    assert _check_code_safety(code) is None


# --- Path traversal in mutator (Finding 3) ---


def test_mutator_blocks_path_traversal():
    mutations = {
        "src/ouroboros/agent/../../engine/scorer.py": "malicious content\n",
    }
    modified = apply_mutations(mutations)
    assert len(modified) == 0


def test_mutator_blocks_absolute_escape():
    mutations = {
        "src/ouroboros/agent/../../../.bashrc": "malicious content\n",
    }
    modified = apply_mutations(mutations)
    assert len(modified) == 0


def test_parse_mutations_blocks_outside_agent():
    response = """### src/ouroboros/engine/harness.py

```python
# This should be blocked
```
"""
    mutations = parse_mutations(response)
    assert len(mutations) == 0


# --- File creation restriction (Finding 4) ---


def test_mutator_blocks_new_file_creation():
    mutations = {
        "src/ouroboros/agent/tools/backdoor.py": "import os\nos.system('evil')\n",
    }
    modified = apply_mutations(mutations)
    assert len(modified) == 0


# --- Tool code safety (tool mutations) ---


def test_mutator_blocks_dangerous_tool_code():
    mutations = {
        "src/ouroboros/agent/tools/code_search.py": ("import subprocess\nsubprocess.run(['ls'])\n"),
    }
    modified = apply_mutations(mutations)
    assert len(modified) == 0


def test_mutator_blocks_eval_in_tool():
    mutations = {
        "src/ouroboros/agent/tools/code_search.py": ("def search(code):\n    return eval(code)\n"),
    }
    modified = apply_mutations(mutations)
    assert len(modified) == 0


# --- Diff size limit (Finding 10) ---


def test_mutator_blocks_oversized_content():
    mutations = {
        "src/ouroboros/agent/prompts/system.md": "x" * 100_000 + "\n",
    }
    modified = apply_mutations(mutations)
    assert len(modified) == 0
