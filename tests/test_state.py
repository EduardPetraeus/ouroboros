"""Tests for the state module."""

import tempfile
from pathlib import Path
from unittest.mock import patch

from ouroboros.engine.state import EvolutionState


def test_new_state():
    with tempfile.TemporaryDirectory() as tmpdir:
        state_path = Path(tmpdir) / "evolution-state.json"
        with patch("ouroboros.engine.state.STATE_PATH", state_path):
            state = EvolutionState.new(target="mini", generations=5)
            assert state.current_generation == "gen-000"
            assert state.target == "mini"
            assert state.generations_total == 5
            assert state.status == "running"
            assert state_path.exists()


def test_checkpoint_and_load():
    with tempfile.TemporaryDirectory() as tmpdir:
        state_path = Path(tmpdir) / "evolution-state.json"
        with patch("ouroboros.engine.state.STATE_PATH", state_path):
            state = EvolutionState.new(target="mini", generations=3)
            state.current_generation = "gen-002"
            state.generations_completed = 2
            state.checkpoint()

            loaded = EvolutionState.load()
            assert loaded is not None
            assert loaded.current_generation == "gen-002"
            assert loaded.generations_completed == 2


def test_load_nonexistent():
    with tempfile.TemporaryDirectory() as tmpdir:
        state_path = Path(tmpdir) / "nonexistent.json"
        with patch("ouroboros.engine.state.STATE_PATH", state_path):
            assert EvolutionState.load() is None


def test_complete():
    with tempfile.TemporaryDirectory() as tmpdir:
        state_path = Path(tmpdir) / "evolution-state.json"
        with patch("ouroboros.engine.state.STATE_PATH", state_path):
            state = EvolutionState.new(target="mini", generations=1)
            state.complete()
            assert state.status == "completed"

            loaded = EvolutionState.load()
            assert loaded.status == "completed"


def test_fail():
    with tempfile.TemporaryDirectory() as tmpdir:
        state_path = Path(tmpdir) / "evolution-state.json"
        with patch("ouroboros.engine.state.STATE_PATH", state_path):
            state = EvolutionState.new(target="mini", generations=1)
            state.fail("test error")
            assert "failed" in state.status

            loaded = EvolutionState.load()
            assert "test error" in loaded.status
