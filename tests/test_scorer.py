"""Tests for the scorer module."""

from ouroboros.engine.scorer import extract_code, score_patch


def test_extract_python_code_block():
    text = """Here is the fix:

```python
def add(a, b):
    return a + b
```

That should work."""
    result = extract_code(text)
    assert result == "def add(a, b):\n    return a + b"


def test_extract_generic_code_block():
    text = """Fix:

```
def add(a, b):
    return a + b
```"""
    result = extract_code(text)
    assert result == "def add(a, b):\n    return a + b"


def test_extract_last_code_block():
    text = """The buggy code:

```python
def add(a, b):
    return a - b
```

Fixed:

```python
def add(a, b):
    return a + b
```"""
    result = extract_code(text)
    assert result == "def add(a, b):\n    return a + b"


def test_extract_no_code():
    assert extract_code("No code here") is None


def test_score_patch_passing():
    problem = {
        "module": "example",
        "code": "def add(a, b):\n    return a - b\n",
        "test_code": "from example import add\n\ndef test_add():\n    assert add(2, 3) == 5\n",
    }
    agent_output = "```python\ndef add(a, b):\n    return a + b\n```"
    result = score_patch(problem, agent_output)
    assert result["resolved"] is True


def test_score_patch_failing():
    problem = {
        "module": "example",
        "code": "def add(a, b):\n    return a - b\n",
        "test_code": "from example import add\n\ndef test_add():\n    assert add(2, 3) == 5\n",
    }
    agent_output = "```python\ndef add(a, b):\n    return a * b\n```"
    result = score_patch(problem, agent_output)
    assert result["resolved"] is False


def test_score_patch_no_code():
    problem = {
        "module": "example",
        "code": "pass",
        "test_code": "pass",
    }
    result = score_patch(problem, "I don't know how to fix this")
    assert result["resolved"] is False
    assert "No code block" in result["error"]
