"""Tests for the mini-benchmark loader."""

from ouroboros.targets.mini_bench import load_problems


def test_load_problems_count():
    problems = load_problems()
    assert len(problems) == 5


def test_problem_structure():
    problems = load_problems()
    for p in problems:
        assert "id" in p
        assert "title" in p
        assert "description" in p
        assert "module" in p
        assert "code" in p
        assert "test_code" in p
        assert len(p["code"]) > 0
        assert len(p["test_code"]) > 0


def test_problems_are_actually_buggy():
    """Verify that the buggy code actually fails its tests."""
    from ouroboros.engine.scorer import score_patch

    problems = load_problems()
    for p in problems:
        # Feed the BUGGY code back — tests should fail
        buggy_output = f"```python\n{p['code']}\n```"
        result = score_patch(p, buggy_output)
        assert not result["resolved"], f"Problem {p['id']} should fail with buggy code"
