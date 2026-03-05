"""Tests for the tracker module."""

import json
import tempfile
from pathlib import Path
from unittest.mock import patch

from ouroboros.engine.tracker import save_results, load_results


def test_save_and_load_results():
    results = [
        {"problem_id": "001", "resolved": True, "error": None, "duration_seconds": 5.0},
        {"problem_id": "002", "resolved": False, "error": "Tests failed", "duration_seconds": 3.0},
    ]
    genome = {"config": {"model": "sonnet", "timeout_seconds": 120}}

    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)
        with patch("ouroboros.engine.tracker.GENERATIONS_DIR", tmppath):
            save_results("gen-test", results, genome)

            data = load_results("gen-test")

            assert data["generation"] == "gen-test"
            assert data["summary"]["total"] == 2
            assert data["summary"]["resolved"] == 1
            assert data["summary"]["resolve_rate"] == 0.5
            assert len(data["results"]) == 2


def test_save_creates_yaml_and_json():
    results = [
        {"problem_id": "001", "resolved": True, "error": None, "duration_seconds": 1.0},
    ]
    genome = {"config": {"model": "sonnet"}}

    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)
        with patch("ouroboros.engine.tracker.GENERATIONS_DIR", tmppath):
            save_results("gen-test", results, genome)

            assert (tmppath / "gen-test.yaml").exists()
            assert (tmppath / "gen-test.json").exists()

            with open(tmppath / "gen-test.json") as f:
                data = json.load(f)
            assert data["summary"]["resolved"] == 1
