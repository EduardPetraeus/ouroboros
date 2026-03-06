"""Tests for the recipes module."""

import tempfile
from pathlib import Path
from unittest.mock import patch

import yaml

from ouroboros.engine.recipes import list_recipes, load_recipe, recipe_to_args


def test_list_recipes():
    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)
        (tmppath / "fast.yaml").write_text("name: fast\n")
        (tmppath / "slow.yaml").write_text("name: slow\n")

        with patch("ouroboros.engine.recipes.RECIPES_DIR", tmppath):
            recipes = list_recipes()
            assert "fast" in recipes
            assert "slow" in recipes


def test_load_recipe():
    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)
        recipe = {
            "name": "test",
            "target": "mini",
            "generations": 3,
            "backend": "claude-cli",
            "model": "haiku",
        }
        (tmppath / "test.yaml").write_text(yaml.dump(recipe))

        with patch("ouroboros.engine.recipes.RECIPES_DIR", tmppath):
            loaded = load_recipe("test")
            assert loaded["name"] == "test"
            assert loaded["generations"] == 3


def test_load_recipe_not_found():
    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)
        with patch("ouroboros.engine.recipes.RECIPES_DIR", tmppath):
            try:
                load_recipe("nonexistent")
                assert False, "Should have raised"
            except FileNotFoundError:
                pass


def test_recipe_to_args():
    recipe = {
        "target": "mini",
        "generations": 3,
        "backend": "openai",
        "model": "gpt-4o",
        "max_problems": 10,
    }
    args = recipe_to_args(recipe)
    assert args["num_generations"] == 3
    assert args["target"] == "mini"
    assert args["backend_name"] == "openai"
    assert args["model"] == "gpt-4o"


def test_real_recipes():
    """Test that the built-in recipes are valid YAML."""
    from ouroboros.engine.recipes import RECIPES_DIR

    if RECIPES_DIR.exists():
        for recipe_file in RECIPES_DIR.glob("*.yaml"):
            data = yaml.safe_load(recipe_file.read_text())
            assert "name" in data or "target" in data
