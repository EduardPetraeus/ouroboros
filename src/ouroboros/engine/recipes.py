"""Recipes: YAML-based evolution configuration presets."""

from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[3]
RECIPES_DIR = REPO_ROOT / "recipes"


def load_recipe(name: str) -> dict:
    """Load a recipe by name from the recipes/ directory.

    Returns a dict with evolution parameters:
        target, generations, backend, model, max_problems, etc.
    """
    recipe_path = RECIPES_DIR / f"{name}.yaml"
    if not recipe_path.exists():
        available = list_recipes()
        raise FileNotFoundError(f"Recipe not found: {name}. Available: {', '.join(available)}")

    data = yaml.safe_load(recipe_path.read_text())
    return data


def list_recipes() -> list[str]:
    """List available recipe names."""
    if not RECIPES_DIR.exists():
        return []

    return sorted(p.stem for p in RECIPES_DIR.glob("*.yaml"))


def recipe_to_args(recipe: dict) -> dict:
    """Convert a recipe dict to evolve() keyword arguments."""
    return {
        "num_generations": recipe.get("generations", 5),
        "target": recipe.get("target", "mini"),
        "start_gen": recipe.get("start_gen"),
        "max_problems": recipe.get("max_problems"),
        "backend_name": recipe.get("backend", "claude-cli"),
        "model": recipe.get("model"),
    }
