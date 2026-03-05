"""Patch writer: generates unified diff patches from code changes."""

import difflib


def generate_patch(original: str, modified: str, filename: str = "file.py") -> str:
    """Generate a unified diff between original and modified code."""
    original_lines = original.splitlines(keepends=True)
    modified_lines = modified.splitlines(keepends=True)

    diff = difflib.unified_diff(
        original_lines,
        modified_lines,
        fromfile=f"a/{filename}",
        tofile=f"b/{filename}",
    )

    return "".join(diff)


def apply_patch_simple(original: str, modified_code: str) -> str:
    """Simple patch application: just return the modified code.

    For gen-000, the agent outputs the complete fixed file,
    so 'applying a patch' is just using the new code directly.
    """
    return modified_code
