"""Tests for the genome diff module."""

import json
import tempfile
from pathlib import Path
from unittest.mock import patch

from ouroboros.engine.genome_diff import diff_generations, diff_text, format_diff


def test_diff_generations():
    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)

        # Create mutation logs
        mut_001 = {
            "generation": "gen-001",
            "parent": "gen-000",
            "mutations": {"prompts/diagnose.md": "modified"},
            "delta": 0.04,
        }
        (tmppath / "gen-001-mutations.json").write_text(json.dumps(mut_001))

        mut_002 = {
            "generation": "gen-002",
            "parent": "gen-001",
            "mutations": {"prompts/fix.md": "modified"},
            "delta": 0.0,
        }
        (tmppath / "gen-002-mutations.json").write_text(json.dumps(mut_002))

        with patch("ouroboros.engine.genome_diff.GENERATIONS_DIR", tmppath):
            changes = diff_generations("gen-000", "gen-002")
            assert len(changes) == 2
            assert changes[0]["generation"] == "gen-001"
            assert changes[1]["generation"] == "gen-002"


def test_format_diff_empty():
    result = format_diff([])
    assert "No changes" in result


def test_format_diff():
    changes = [
        {"generation": "gen-001", "file": "prompts/fix.md", "status": "modified", "delta": 0.04},
    ]
    result = format_diff(changes)
    assert "gen-001" in result
    assert "fix.md" in result


def test_diff_text():
    a = "line1\nline2\nline3\n"
    b = "line1\nline2_changed\nline3\n"
    result = diff_text(a, b)
    assert "-line2" in result
    assert "+line2_changed" in result
