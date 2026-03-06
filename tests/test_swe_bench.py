"""Tests for the SWE-bench adapter (mock-based, no real dataset)."""

import pytest

from ouroboros.targets.swe_bench import _estimate_difficulty, load_problems_mock
from ouroboros.targets.swe_bench_scorer import mock_score_swe_bench_patch


def test_load_problems_mock():
    problems = load_problems_mock()
    assert len(problems) == 1
    assert problems[0]["id"] == "swe-mock-001"
    assert problems[0]["repo"] == "mock/repo"


def test_mock_problem_structure():
    problems = load_problems_mock()
    p = problems[0]
    assert "id" in p
    assert "title" in p
    assert "description" in p
    assert "module" in p
    assert "code" in p
    assert "test_code" in p


def test_estimate_difficulty_easy():
    assert _estimate_difficulty({"patch": "line\n" * 5}) == "easy"


def test_estimate_difficulty_medium():
    assert _estimate_difficulty({"patch": "line\n" * 30}) == "medium"


def test_estimate_difficulty_hard():
    assert _estimate_difficulty({"patch": "line\n" * 60}) == "hard"


def test_mock_scorer_passing():
    problem = load_problems_mock()[0]
    agent_output = (
        "```python\ndef custom_range(start, end):\n    return list(range(start, end))\n```"
    )
    result = mock_score_swe_bench_patch(problem, agent_output)
    assert result["resolved"] is True


def test_mock_scorer_failing():
    problem = load_problems_mock()[0]
    # Feed back the buggy code
    agent_output = f"```python\n{problem['code']}\n```"
    result = mock_score_swe_bench_patch(problem, agent_output)
    assert result["resolved"] is False


def test_load_problems_requires_datasets():
    with pytest.raises(RuntimeError, match="datasets"):
        from ouroboros.targets.swe_bench import load_problems

        load_problems()
