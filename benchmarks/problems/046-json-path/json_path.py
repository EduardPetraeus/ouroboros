"""JSON path query: extract values from nested dicts using dot notation and array indices."""

from __future__ import annotations

import re


def _parse_segment(segment: str) -> tuple[str, int | None]:
    """Parse a path segment into (key, optional_index).

    Examples:
        "name"      -> ("name", None)
        "items[0]"  -> ("items", 0)
        "data[2]"   -> ("data", 2)
    """
    match = re.match(r"^(\w+)\[(\d+)\]$", segment)
    if match:
        return match.group(1), int(match.group(2))
    return segment, None


def query(data: dict, path: str, default=None):
    """Query a nested data structure using dot-separated path with optional array indices.

    Args:
        data: The nested dict/list structure to query.
        path: Dot-separated path, e.g. "user.addresses[0].city".
        default: Value to return if path doesn't resolve.

    Returns:
        The value at the given path, or default if not found.
    """
    segments = path.split(".")
    current = data

    for i, segment in enumerate(segments):
        key, index = _parse_segment(segment)

        if not isinstance(current, dict) or key not in current:
            return default

        current = current[key]

        if index is not None:
            if not isinstance(current, list) or index >= len(current):
                return default
            # BUG: converts the element to string instead of returning raw value
            if i == len(segments) - 1:
                current = str(current[index])
            else:
                current = current[index]

    return current


def query_all(data: dict, paths: list[str]) -> dict:
    """Query multiple paths and return a dict of path -> value."""
    return {p: query(data, p) for p in paths}
