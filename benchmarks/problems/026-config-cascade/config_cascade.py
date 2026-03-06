"""Config cascade: merges user overrides into default configuration."""

from __future__ import annotations

from defaults import get_defaults


def deep_merge(base: dict, overrides: dict) -> dict:
    """Recursively merge overrides into base dict.

    For nested dicts, should merge keys rather than replacing the whole dict.
    For non-dict values, the override wins.
    """
    result = base.copy()
    for key, value in overrides.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = value
        else:
            result[key] = value
    return result


def load_config(overrides: dict | None = None) -> dict:
    """Load configuration with defaults, applying any overrides via deep merge."""
    config = get_defaults()
    if overrides:
        config = deep_merge(config, overrides)
    return config


def get_nested(config: dict, dotted_key: str, default=None):
    """Retrieve a nested config value using dot notation.

    Example: get_nested(config, "database.pool.max_size") -> 10
    """
    keys = dotted_key.split(".")
    current = config
    for key in keys:
        if isinstance(current, dict) and key in current:
            current = current[key]
        else:
            return default
    return current
