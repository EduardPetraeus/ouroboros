"""Tests for the problem builder module."""

import tempfile
from pathlib import Path
from unittest.mock import patch

from ouroboros.engine.problem_builder import create_problem, validate_problem


def test_create_problem():
    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)
        with patch("ouroboros.engine.problem_builder.PROBLEMS_DIR", tmppath):
            result = create_problem(
                problem_id="999",
                slug="test-problem",
                title="Test Problem",
                description="A test problem",
                module="test_mod",
                buggy_code="def foo():\n    return 1\n",
                test_code="from test_mod import foo\ndef test_foo():\n    assert foo() == 2\n",
            )

            assert result.exists()
            assert (result / "problem.yaml").exists()
            assert (result / "test_mod.py").exists()
            assert (result / "test_test_mod.py").exists()


def test_create_problem_with_extras():
    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)
        with patch("ouroboros.engine.problem_builder.PROBLEMS_DIR", tmppath):
            result = create_problem(
                problem_id="998",
                slug="multi-file",
                title="Multi File",
                description="A multi-file problem",
                module="main_mod",
                buggy_code="from helper import add\ndef calc(x):\n    return add(x, 1)\n",
                test_code="from main_mod import calc\ndef test_calc():\n    assert calc(1) == 2\n",
                extra_modules={"helper": "def add(a, b):\n    return a + b\n"},
            )

            assert (result / "helper.py").exists()


def test_validate_problem():
    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)
        with patch("ouroboros.engine.problem_builder.PROBLEMS_DIR", tmppath):
            result = create_problem(
                problem_id="997",
                slug="valid",
                title="Valid Problem",
                description="A valid problem",
                module="valid_mod",
                buggy_code="def x():\n    pass\n",
                test_code="pass\n",
            )

            errors = validate_problem(result)
            assert len(errors) == 0


def test_validate_missing_files():
    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)
        # Create incomplete problem
        (tmppath / "problem.yaml").write_text(
            "id: '999'\ntitle: Test\ndescription: Test\nmodule: missing\n"
        )
        errors = validate_problem(tmppath)
        assert any("missing" in e.lower() for e in errors)
