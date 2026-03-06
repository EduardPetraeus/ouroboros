"""Simple template engine with {{ variable }} substitution."""

from __future__ import annotations

import re

# Matches {{ var }} or {{ var | default: value }}
PLACEHOLDER_RE = re.compile(r"\{\{\s*(\w+)(?:\s*\|\s*default:\s*(.+?))?\s*\}\}")


def _find_placeholders(template: str) -> list[tuple[str, str, str | None]]:
    """Find all placeholders in a template.

    Returns list of (full_match, var_name, default_value_or_None).
    """
    results = []
    for match in PLACEHOLDER_RE.finditer(template):
        full = match.group(0)
        var_name = match.group(1)
        default_val = match.group(2)
        if default_val is not None:
            default_val = default_val.strip()
        results.append((full, var_name, default_val))
    return results


def render(template: str, context: dict[str, str] | None = None) -> str:
    """Render a template by replacing {{ var }} placeholders with context values.

    Args:
        template: Template string with {{ variable }} placeholders.
        context: Dict mapping variable names to their string values.

    Returns:
        Rendered string with placeholders replaced.

    Raises:
        KeyError: If a variable has no value in context and no default.
    """
    if context is None:
        context = {}

    placeholders = _find_placeholders(template)
    seen = set()
    result = template

    for full_match, var_name, default_val in placeholders:
        if var_name in seen:
            continue
        seen.add(var_name)

        if var_name in context:
            value = str(context[var_name])
        elif default_val is not None:
            value = default_val
        else:
            raise KeyError(f"Template variable '{var_name}' not found in context")

        # BUG: count=1 means only the first occurrence is replaced
        result = result.replace(full_match, value, 1)

    return result


def render_multi(templates: list[str], context: dict[str, str]) -> list[str]:
    """Render multiple templates with the same context."""
    return [render(t, context) for t in templates]
