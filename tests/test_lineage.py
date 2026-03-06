"""Tests for the lineage module."""

import json
import tempfile
from pathlib import Path
from unittest.mock import patch

from ouroboros.engine.lineage import LineageGraph


def _create_test_generations(tmpdir: Path):
    """Create test generation data for lineage tests."""
    # gen-000 results
    gen_000 = {
        "generation": "gen-000",
        "summary": {"total": 25, "resolved": 23, "resolve_rate": 0.92},
        "results": [],
    }
    (tmpdir / "gen-000.json").write_text(json.dumps(gen_000))

    # gen-001 results
    gen_001 = {
        "generation": "gen-001",
        "summary": {"total": 25, "resolved": 24, "resolve_rate": 0.96},
        "results": [],
    }
    (tmpdir / "gen-001.json").write_text(json.dumps(gen_001))

    # gen-001 mutation log
    mut_001 = {
        "generation": "gen-001",
        "parent": "gen-000",
        "mutations": {"src/ouroboros/agent/prompts/diagnose.md": "modified"},
        "resolve_rate_before": 0.92,
        "resolve_rate_after": 0.96,
        "delta": 0.04,
    }
    (tmpdir / "gen-001-mutations.json").write_text(json.dumps(mut_001))

    # gen-002 results
    gen_002 = {
        "generation": "gen-002",
        "summary": {"total": 25, "resolved": 24, "resolve_rate": 0.96},
        "results": [],
    }
    (tmpdir / "gen-002.json").write_text(json.dumps(gen_002))

    # gen-002 mutation log
    mut_002 = {
        "generation": "gen-002",
        "parent": "gen-001",
        "mutations": {"src/ouroboros/agent/prompts/fix.md": "modified"},
        "resolve_rate_before": 0.96,
        "resolve_rate_after": 0.96,
        "delta": 0.0,
    }
    (tmpdir / "gen-002-mutations.json").write_text(json.dumps(mut_002))


def test_lineage_graph_loads():
    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)
        _create_test_generations(tmppath)

        with patch("ouroboros.engine.lineage.GENERATIONS_DIR", tmppath):
            graph = LineageGraph()
            assert len(graph.nodes) == 3
            assert "gen-000" in graph.nodes
            assert "gen-001" in graph.nodes
            assert "gen-002" in graph.nodes


def test_lineage_chain():
    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)
        _create_test_generations(tmppath)

        with patch("ouroboros.engine.lineage.GENERATIONS_DIR", tmppath):
            graph = LineageGraph()
            chain = graph.get_chain("gen-002")
            assert len(chain) == 3
            assert chain[0].generation == "gen-000"
            assert chain[1].generation == "gen-001"
            assert chain[2].generation == "gen-002"


def test_lineage_best_mutations():
    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)
        _create_test_generations(tmppath)

        with patch("ouroboros.engine.lineage.GENERATIONS_DIR", tmppath):
            graph = LineageGraph()
            best = graph.best_mutations()
            assert len(best) == 1
            assert best[0].generation == "gen-001"
            assert best[0].delta == 0.04


def test_lineage_compute_diffs():
    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)
        _create_test_generations(tmppath)

        with patch("ouroboros.engine.lineage.GENERATIONS_DIR", tmppath):
            graph = LineageGraph()
            diffs = graph.compute_diffs()
            assert len(diffs) == 2


def test_lineage_to_dict():
    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)
        _create_test_generations(tmppath)

        with patch("ouroboros.engine.lineage.GENERATIONS_DIR", tmppath):
            graph = LineageGraph()
            data = graph.to_dict()
            assert "generations" in data
            assert "chain" in data
            assert "best_mutations" in data
            assert len(data["chain"]) == 3


def test_lineage_empty():
    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)
        with patch("ouroboros.engine.lineage.GENERATIONS_DIR", tmppath):
            graph = LineageGraph()
            assert len(graph.nodes) == 0
            assert graph.get_chain() == []
