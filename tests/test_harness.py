"""Tests for the harness module."""

from ouroboros.engine.harness import load_genome, build_prompt
from ouroboros.targets.mini_bench import load_problems


def test_load_genome():
    genome = load_genome()
    assert "prompts" in genome
    assert "config" in genome
    assert "system" in genome["prompts"]
    assert "model" in genome["config"]


def test_build_prompt():
    genome = load_genome()
    problems = load_problems()
    problem = problems[0]

    system_prompt, user_message = build_prompt(genome, problem)

    assert len(system_prompt) > 0
    assert "## Issue" in user_message
    assert "## Buggy Code" in user_message
    assert problem["module"] in user_message
