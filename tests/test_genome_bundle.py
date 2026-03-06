"""Tests for the genome bundle module."""

import tempfile
from pathlib import Path

import yaml

from ouroboros.engine.genome_bundle import export_genome, import_genome


def test_export_genome():
    with tempfile.NamedTemporaryFile(suffix=".yaml", delete=False) as f:
        output_path = f.name

    export_genome(output_path)

    bundle = yaml.safe_load(Path(output_path).read_text())
    assert "prompts" in bundle
    assert "tools" in bundle
    assert "config" in bundle
    assert "system" in bundle["prompts"]
    assert "model" in bundle["config"]

    Path(output_path).unlink()


def test_export_import_roundtrip():
    with tempfile.NamedTemporaryFile(suffix=".yaml", delete=False) as f:
        output_path = f.name

    export_genome(output_path)
    modified = import_genome(output_path)

    assert len(modified) > 0
    assert any("config.yaml" in m for m in modified)

    Path(output_path).unlink()
